package com.feyobas.pulselens.health

import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.PermissionController
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.HeartRateRecord
import androidx.health.connect.client.records.HeartRateVariabilityRmssdRecord
import androidx.health.connect.client.records.Record
import androidx.health.connect.client.records.RestingHeartRateRecord
import androidx.health.connect.client.request.ReadRecordsRequest
import androidx.health.connect.client.time.TimeRangeFilter
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.time.Instant
import kotlin.reflect.KClass

/**
 * Passive heart rate, resting heart rate and HRV (RMSSD) from Health Connect.
 * Works without Samsung partner approval: Samsung Health (Galaxy Watch) syncs its readings to Health Connect.
 * Called from the Java plugin; results come back as JSON through [Callback].
 */
object HealthConnectBridge {
    interface Callback { fun done(result: JSONObject?, error: String?) }

    val PERMISSIONS: Set<String> = setOf(
        HealthPermission.getReadPermission(HeartRateRecord::class),
        HealthPermission.getReadPermission(RestingHeartRateRecord::class),
        HealthPermission.getReadPermission(HeartRateVariabilityRmssdRecord::class)
    )

    /** "available", "update_required" or "unavailable". */
    @JvmStatic
    fun status(ctx: Context): String {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P) return "unavailable"
        return when (HealthConnectClient.getSdkStatus(ctx)) {
            HealthConnectClient.SDK_AVAILABLE -> "available"
            HealthConnectClient.SDK_UNAVAILABLE_PROVIDER_UPDATE_REQUIRED -> "update_required"
            else -> "unavailable"
        }
    }

    @JvmStatic
    fun permissionIntent(ctx: Context): Intent =
        PermissionController.createRequestPermissionResultContract().createIntent(ctx, PERMISSIONS)

    @JvmStatic
    fun grantedFromResult(resultCode: Int, data: Intent?): Int =
        PermissionController.createRequestPermissionResultContract().parseResult(resultCode, data).intersect(PERMISSIONS).size

    @JvmStatic
    fun granted(ctx: Context, cb: Callback) {
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val g = HealthConnectClient.getOrCreate(ctx).permissionController.getGrantedPermissions()
                val o = JSONObject()
                o.put("heartRate", g.contains(HealthPermission.getReadPermission(HeartRateRecord::class)))
                o.put("resting", g.contains(HealthPermission.getReadPermission(RestingHeartRateRecord::class)))
                o.put("hrv", g.contains(HealthPermission.getReadPermission(HeartRateVariabilityRmssdRecord::class)))
                cb.done(o, null)
            } catch (e: Throwable) { cb.done(null, e.message ?: e.toString()) }
        }
    }

    private suspend fun <T : Record> readAll(client: HealthConnectClient, type: KClass<T>, since: Instant, max: Int): List<T> {
        val out = ArrayList<T>()
        var token: String? = null
        do {
            val resp = client.readRecords(ReadRecordsRequest(type, TimeRangeFilter.after(since), ascendingOrder = true, pageSize = 1000, pageToken = token))
            out.addAll(resp.records)
            token = resp.pageToken
        } while (token != null && out.size < max)
        return out
    }

    /** Reads everything since [sinceMs]. Missing permissions just give empty arrays. */
    @JvmStatic
    fun read(ctx: Context, sinceMs: Long, cb: Callback) {
        CoroutineScope(Dispatchers.IO).launch {
            try {
                val client = HealthConnectClient.getOrCreate(ctx)
                val g = client.permissionController.getGrantedPermissions()
                val since = Instant.ofEpochMilli(sinceMs)
                val hrT = JSONArray(); val hrV = JSONArray(); val hrM = JSONArray()
                if (g.contains(HealthPermission.getReadPermission(HeartRateRecord::class))) {
                    val recs = readAll(client, HeartRateRecord::class, since, 40000)
                    for (r in recs) for (s in r.samples) {
                        hrT.put(s.time.toEpochMilli()); hrV.put(s.beatsPerMinute); hrM.put(0)
                    }
                }
                val rsT = JSONArray(); val rsV = JSONArray()
                if (g.contains(HealthPermission.getReadPermission(RestingHeartRateRecord::class))) {
                    for (r in readAll(client, RestingHeartRateRecord::class, since, 5000)) { rsT.put(r.time.toEpochMilli()); rsV.put(r.beatsPerMinute) }
                }
                val hvT = JSONArray(); val hvV = JSONArray()
                if (g.contains(HealthPermission.getReadPermission(HeartRateVariabilityRmssdRecord::class))) {
                    for (r in readAll(client, HeartRateVariabilityRmssdRecord::class, since, 20000)) { hvT.put(r.time.toEpochMilli()); hvV.put(r.heartRateVariabilityMillis) }
                }
                val o = JSONObject()
                o.put("source", "Health Connect")
                o.put("t", hrT); o.put("hr", hrV); o.put("motion", hrM)
                o.put("restT", rsT); o.put("rest", rsV)
                o.put("hrvT", hvT); o.put("hrv", hvV); o.put("hrvKind", "rmssd")
                cb.done(o, null)
            } catch (e: Throwable) { cb.done(null, e.message ?: e.toString()) }
        }
    }
}

package com.feyobas.pulselens.hcseed

import android.app.Activity
import android.os.Bundle
import android.util.Log
import androidx.health.connect.client.HealthConnectClient
import androidx.health.connect.client.permission.HealthPermission
import androidx.health.connect.client.records.HeartRateRecord
import androidx.health.connect.client.records.HeartRateVariabilityRmssdRecord
import androidx.health.connect.client.records.Record
import androidx.health.connect.client.records.RestingHeartRateRecord
import androidx.health.connect.client.records.metadata.Metadata
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.ZoneOffset
import kotlin.math.max
import kotlin.random.Random

/**
 * adb shell am start -n com.feyobas.pulselens.hcseed/.SeedActivity --ei days 14 --ef rest 57 --ef rmssd 36
 * Writes [days] full days plus today (07:00-23:00 every 5 min, 1 in 10 readings "active"), one resting heart
 * rate per day and 4 RMSSD readings per day. Logs "HCSEED_OK ..." or "HCSEED_ERR ..." (tag PulseLensSim).
 * Same model as tests/sim/watchsim.py passive().
 */
class SeedActivity : Activity() {
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        val days = intent.getIntExtra("days", 14)
        val rest = intent.getFloatExtra("rest", 57f).toDouble()
        val rmssd = intent.getFloatExtra("rmssd", 36f).toDouble()
        val hrSed = intent.getFloatExtra("hrSed", 64f).toDouble()
        val hrAct = intent.getFloatExtra("hrAct", 112f).toDouble()
        CoroutineScope(Dispatchers.IO).launch {
            try {
                Log.i(TAG, "sdk status " + HealthConnectClient.getSdkStatus(this@SeedActivity))
                val client = HealthConnectClient.getOrCreate(this@SeedActivity)
                val need = setOf(
                    HealthPermission.getWritePermission(HeartRateRecord::class),
                    HealthPermission.getWritePermission(RestingHeartRateRecord::class),
                    HealthPermission.getWritePermission(HeartRateVariabilityRmssdRecord::class))
                val granted = client.permissionController.getGrantedPermissions()
                if (!granted.containsAll(need)) { Log.e(TAG, "HCSEED_ERR missing permissions: " + (need - granted)); finish(); return@launch }
                val rnd = Random(7)
                val zone = ZoneId.systemDefault()
                val now = Instant.now()
                val today = LocalDate.now(zone)
                val recs = ArrayList<Record>()
                var nHr = 0; var nRest = 0; var nHrv = 0
                for (d in days downTo 0) {
                    val day = today.minusDays(d.toLong())
                    val d0 = day.atStartOfDay(zone).toInstant()
                    var a = d0.plusSeconds(7 * 3600L); var e = d0.plusSeconds(23 * 3600L); var stepS = 300L
                    if (d == 0) {
                        e = now.minusSeconds(60)
                        a = if (e.epochSecond - d0.epochSecond > 8 * 3600) e.minusSeconds(8 * 3600L) else maxOf(d0, e.minusSeconds(50 * 60L))
                        stepS = max(60L, (e.epochSecond - a.epochSecond) / 60)
                    }
                    var t = a; var k = 0
                    while (t.isBefore(e)) {
                        val active = k % 10 == 3
                        val bpm = Math.round((if (active) hrAct else hrSed) + rnd.nextDouble(-2.5, 2.5))
                        val off: ZoneOffset = zone.rules.getOffset(t)
                        recs += HeartRateRecord(startTime = t, startZoneOffset = off, endTime = t.plusSeconds(1), endZoneOffset = off,
                            samples = listOf(HeartRateRecord.Sample(time = t, beatsPerMinute = bpm)), metadata = Metadata.manualEntry())
                        nHr++; k++; t = t.plusSeconds(stepS)
                    }
                    val rt = if (d == 0) maxOf(d0, now.minusSeconds(120)) else d0.plusSeconds(6 * 3600L)
                    recs += RestingHeartRateRecord(time = rt, zoneOffset = zone.rules.getOffset(rt),
                        beatsPerMinute = Math.round(rest + listOf(-1, 0, 0, 1)[rnd.nextInt(4)]), metadata = Metadata.manualEntry())
                    nRest++
                    val per = if (d == 0) 2 else 4
                    for (j in 0 until per) {
                        val ht = a.plusSeconds(((e.epochSecond - a.epochSecond) * (j + 0.5) / per).toLong())
                        recs += HeartRateVariabilityRmssdRecord(time = ht, zoneOffset = zone.rules.getOffset(ht),
                            heartRateVariabilityMillis = rmssd + rnd.nextDouble(-3.0, 3.0), metadata = Metadata.manualEntry())
                        nHrv++
                    }
                }
                for (chunk in recs.chunked(500)) client.insertRecords(chunk)
                Log.i(TAG, "HCSEED_OK hr=$nHr rest=$nRest hrv=$nHrv zone=$zone")
            } catch (t: Throwable) {
                Log.e(TAG, "HCSEED_ERR " + t, t)
            }
            finish()
        }
    }

    companion object { const val TAG = "PulseLensSim" }
}

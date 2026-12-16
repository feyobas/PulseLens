import Foundation
import Capacitor
import HealthKit

/// Apple Watch ECG + heart-rate bridge for PulseLens.
/// JS: Capacitor.registerPlugin('PulseLensHealth')
@objc(PulseLensHealthPlugin)
public class PulseLensHealthPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "PulseLensHealthPlugin"
    public let jsName = "PulseLensHealth"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "isAvailable", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "requestAuthorization", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "listEcgs", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getEcg", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getHeartRates", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getPassive", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "passiveStatus", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "requestPassive", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "secureLoad", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "secureSave", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "secureWipe", returnType: CAPPluginReturnPromise)
    ]

    private let store = HKHealthStore()
    private var readTypes: Set<HKObjectType> {
        var s: Set<HKObjectType> = [HKObjectType.electrocardiogramType()]
        if let hr = HKObjectType.quantityType(forIdentifier: .heartRate) { s.insert(hr) }
        if let hrv = HKObjectType.quantityType(forIdentifier: .heartRateVariabilitySDNN) { s.insert(hrv) }
        if let rest = HKObjectType.quantityType(forIdentifier: .restingHeartRate) { s.insert(rest) }
        return s
    }

    @objc func isAvailable(_ call: CAPPluginCall) {
        call.resolve(["platform": "ios", "available": HKHealthStore.isHealthDataAvailable(), "ecg": true, "heartRate": true])
    }

    @objc func requestAuthorization(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else { call.reject("HealthKit bu cihazda yok"); return }
        store.requestAuthorization(toShare: nil, read: readTypes) { ok, err in
            if let err = err { call.reject(err.localizedDescription); return }
            call.resolve(["granted": ok])
        }
    }

    private func since(_ call: CAPPluginCall, defaultDays: Double) -> Date {
        if let ms = call.getDouble("since") { return Date(timeIntervalSince1970: ms / 1000) }
        return Date().addingTimeInterval(-defaultDays * 86400)
    }

    @objc func listEcgs(_ call: CAPPluginCall) {
        let pred = HKQuery.predicateForSamples(withStart: since(call, defaultDays: 365), end: Date(), options: [])
        let sort = NSSortDescriptor(key: HKSampleSortIdentifierStartDate, ascending: false)
        let limit = call.getInt("limit") ?? 100
        let q = HKSampleQuery(sampleType: HKObjectType.electrocardiogramType(), predicate: pred, limit: limit, sortDescriptors: [sort]) { _, samples, err in
            if let err = err { call.reject(err.localizedDescription); return }
            let bpm = HKUnit.count().unitDivided(by: .minute())
            let list: [[String: Any]] = (samples as? [HKElectrocardiogram] ?? []).map { e in
                var d: [String: Any] = [
                    "id": e.uuid.uuidString,
                    "start": e.startDate.timeIntervalSince1970 * 1000,
                    "end": e.endDate.timeIntervalSince1970 * 1000,
                    "fs": e.samplingFrequency?.doubleValue(for: .hertz()) ?? 512,
                    "n": e.numberOfVoltageMeasurements,
                    "classification": e.classification.rawValue,
                    "source": "Apple Watch"
                ]
                if let hr = e.averageHeartRate?.doubleValue(for: bpm) { d["avgHR"] = hr }
                return d
            }
            call.resolve(["ecgs": list])
        }
        store.execute(q)
    }

    @objc func getEcg(_ call: CAPPluginCall) {
        guard let idStr = call.getString("id"), let uuid = UUID(uuidString: idStr) else { call.reject("id gerekli"); return }
        let q = HKSampleQuery(sampleType: HKObjectType.electrocardiogramType(), predicate: HKQuery.predicateForObject(with: uuid), limit: 1, sortDescriptors: nil) { [weak self] _, samples, err in
            guard let self = self else { return }
            if let err = err { call.reject(err.localizedDescription); return }
            guard let ecg = (samples as? [HKElectrocardiogram])?.first else { call.reject((Locale.preferredLanguages.first ?? "").hasPrefix("tr") ? "EKG bulunamadı" : "ECG not found"); return }
            var values = [Float]()
            values.reserveCapacity(ecg.numberOfVoltageMeasurements)
            let mV = HKUnit.voltUnit(with: .milli)
            let vq = HKElectrocardiogramQuery(ecg) { _, result in
                switch result {
                case .measurement(let m):
                    if let v = m.quantity(for: .appleWatchSimilarToLeadI) { values.append(Float(v.doubleValue(for: mV))) }
                case .done:
                    let data = values.withUnsafeBufferPointer { Data(buffer: $0) }
                    call.resolve([
                        "id": idStr,
                        "start": ecg.startDate.timeIntervalSince1970 * 1000,
                        "fs": ecg.samplingFrequency?.doubleValue(for: .hertz()) ?? 512,
                        "samples": data.base64EncodedString(),
                        "format": "float32le"
                    ])
                case .error(let e):
                    call.reject(e.localizedDescription)
                @unknown default:
                    break
                }
            }
            self.store.execute(vq)
        }
        store.execute(q)
    }

    @objc func getHeartRates(_ call: CAPPluginCall) {
        guard let type = HKObjectType.quantityType(forIdentifier: .heartRate) else { call.reject("heartRate yok"); return }
        let pred = HKQuery.predicateForSamples(withStart: since(call, defaultDays: 60), end: Date(), options: [])
        let sort = NSSortDescriptor(key: HKSampleSortIdentifierStartDate, ascending: true)
        let q = HKSampleQuery(sampleType: type, predicate: pred, limit: HKObjectQueryNoLimit, sortDescriptors: [sort]) { _, samples, err in
            if let err = err { call.reject(err.localizedDescription); return }
            let bpm = HKUnit.count().unitDivided(by: .minute())
            // compact arrays: t (ms), hr, motion (0 unknown, 1 sedentary, 2 active)
            var t = [Double](), hr = [Double](), mo = [Int]()
            for s in (samples as? [HKQuantitySample] ?? []) {
                t.append(s.startDate.timeIntervalSince1970 * 1000)
                hr.append(s.quantity.doubleValue(for: bpm))
                mo.append((s.metadata?[HKMetadataKeyHeartRateMotionContext] as? NSNumber)?.intValue ?? 0)
            }
            call.resolve(["t": t, "hr": hr, "motion": mo])
        }
        store.execute(q)
    }

    // MARK: - Passive readings (background heart rate, resting heart rate, HRV SDNN) recorded by Apple Watch
    @objc func passiveStatus(_ call: CAPPluginCall) {
        // HealthKit never tells an app whether read access was granted; "asked" means the sheet was shown once.
        call.resolve(["status": HKHealthStore.isHealthDataAvailable() ? "available" : "unavailable"])
    }

    @objc func requestPassive(_ call: CAPPluginCall) { requestAuthorization(call) }

    private func quantities(_ id: HKQuantityTypeIdentifier, _ unit: HKUnit, since: Date, done: @escaping ([Double], [Double], [Int]) -> Void) {
        guard let type = HKObjectType.quantityType(forIdentifier: id) else { done([], [], []); return }
        let pred = HKQuery.predicateForSamples(withStart: since, end: Date(), options: [])
        let sort = NSSortDescriptor(key: HKSampleSortIdentifierStartDate, ascending: true)
        let q = HKSampleQuery(sampleType: type, predicate: pred, limit: HKObjectQueryNoLimit, sortDescriptors: [sort]) { _, samples, _ in
            var t = [Double](), v = [Double](), mo = [Int]()
            for s in (samples as? [HKQuantitySample] ?? []) {
                t.append(s.startDate.timeIntervalSince1970 * 1000)
                v.append(s.quantity.doubleValue(for: unit))
                mo.append((s.metadata?[HKMetadataKeyHeartRateMotionContext] as? NSNumber)?.intValue ?? 0)
            }
            done(t, v, mo)
        }
        store.execute(q)
    }

    @objc func getPassive(_ call: CAPPluginCall) {
        let since = self.since(call, defaultDays: 30)
        let bpm = HKUnit.count().unitDivided(by: .minute())
        quantities(.heartRate, bpm, since: since) { t, hr, mo in
            self.quantities(.restingHeartRate, bpm, since: since) { rt, rv, _ in
                self.quantities(.heartRateVariabilitySDNN, .secondUnit(with: .milli), since: since) { ht, hv, _ in
                    call.resolve(["source": "Apple Health", "t": t, "hr": hr, "motion": mo, "restT": rt, "rest": rv, "hrvT": ht, "hrv": hv, "hrvKind": "sdnn"])
                }
            }
        }
    }

    // MARK: - Encrypted app state (iOS Data Protection: encrypted at rest, unreadable while locked, not backed up)
    private var stateURL: URL {
        let dir = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir.appendingPathComponent("pulselens-state.json")
    }

    @objc func secureLoad(_ call: CAPPluginCall) {
        guard let d = try? Data(contentsOf: stateURL), let s = String(data: d, encoding: .utf8) else {
            call.resolve(["exists": false]); return
        }
        call.resolve(["exists": true, "data": s])
    }

    @objc func secureSave(_ call: CAPPluginCall) {
        guard let s = call.getString("data") else { call.reject("data gerekli"); return }
        do {
            var url = stateURL
            try Data(s.utf8).write(to: url, options: [.atomic, .completeFileProtection])
            var rv = URLResourceValues()
            rv.isExcludedFromBackup = true
            try url.setResourceValues(rv)
            call.resolve()
        } catch {
            call.reject(error.localizedDescription)
        }
    }

    @objc func secureWipe(_ call: CAPPluginCall) {
        try? FileManager.default.removeItem(at: stateURL)
        call.resolve()
    }
}

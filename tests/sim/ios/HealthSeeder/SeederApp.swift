import SwiftUI
import HealthKit

// Same model as tests/sim/watchsim.py PASSIVE / passive(): 14 past days plus today,
// heart rate every 5 minutes 07:00-23:00 (1 in 10 readings marked "active" by motion context),
// one resting heart rate per day, 4 HRV (SDNN) readings per day (2 today).
private let DAYS = 14, REST = 57.0, SDNN = 48.0, HR_SED = 64.0, HR_ACT = 112.0

@main
struct SeederApp: App {
    var body: some Scene { WindowGroup { SeedView() } }
}

struct SeedView: View {
    @State private var status = "SEED_WAIT"
    var body: some View {
        VStack(spacing: 24) {
            Button("Seed") { status = "SEED_RUNNING"; Task { status = await seed() } }.accessibilityIdentifier("seedButton")
            Text(status).font(.title3).padding().accessibilityIdentifier("seedStatus")
        }
    }
}

private struct LCG { // deterministic noise
    var s: UInt64 = 7
    mutating func next(_ a: Double, _ b: Double) -> Double {
        s = s &* 6364136223846793005 &+ 1442695040888963407
        return a + (b - a) * Double(s >> 11) / Double(1 << 53)
    }
}

func seed() async -> String {
    guard HKHealthStore.isHealthDataAvailable() else { return "SEED_ERR health data unavailable" }
    let store = HKHealthStore()
    let hr = HKQuantityType(.heartRate), rest = HKQuantityType(.restingHeartRate), hrv = HKQuantityType(.heartRateVariabilitySDNN)
    do { try await store.requestAuthorization(toShare: [hr, rest, hrv], read: []) }
    catch { return "SEED_ERR authorization: \(error.localizedDescription)" }
    for t in [hr, rest, hrv] where store.authorizationStatus(for: t) != .sharingAuthorized {
        return "SEED_ERR not authorized for \(t.identifier)"
    }
    let bpm = HKUnit.count().unitDivided(by: .minute()), ms = HKUnit.secondUnit(with: .milli)
    var rnd = LCG(), objs: [HKObject] = [], nHr = 0, nRest = 0, nHrv = 0
    let cal = Calendar.current, now = Date(), today = cal.startOfDay(for: now)
    for d in stride(from: DAYS, through: 0, by: -1) {
        let d0 = cal.date(byAdding: .day, value: -d, to: today)!
        var a = d0.addingTimeInterval(7 * 3600), e = d0.addingTimeInterval(23 * 3600), step = 300.0
        if d == 0 {
            e = now.addingTimeInterval(-60)
            a = max(d0, e.addingTimeInterval(e.timeIntervalSince(d0) > 8 * 3600 ? -8 * 3600 : -50 * 60))
            step = max(60, e.timeIntervalSince(a) / 60)
        }
        var t = a, k = 0
        while t < e {
            let active = k % 10 == 3
            let v = ((active ? HR_ACT : HR_SED) + rnd.next(-2.5, 2.5)).rounded()
            let ctx: HKHeartRateMotionContext = active ? .active : .sedentary
            objs.append(HKQuantitySample(type: hr, quantity: HKQuantity(unit: bpm, doubleValue: v), start: t, end: t,
                                         metadata: [HKMetadataKeyHeartRateMotionContext: NSNumber(value: ctx.rawValue)]))
            nHr += 1; k += 1; t = t.addingTimeInterval(step)
        }
        let rt = d == 0 ? max(d0, now.addingTimeInterval(-120)) : d0.addingTimeInterval(6 * 3600)
        objs.append(HKQuantitySample(type: rest, quantity: HKQuantity(unit: bpm, doubleValue: REST + [-1, 0, 0, 1][Int(rnd.next(0, 3.999))]), start: rt, end: rt))
        nRest += 1
        let per = d == 0 ? 2 : 4
        for j in 0..<per {
            let ht = a.addingTimeInterval(e.timeIntervalSince(a) * (Double(j) + 0.5) / Double(per))
            objs.append(HKQuantitySample(type: hrv, quantity: HKQuantity(unit: ms, doubleValue: SDNN + rnd.next(-3, 3)), start: ht, end: ht))
            nHrv += 1
        }
    }
    do {
        var i = 0
        while i < objs.count { try await store.save(Array(objs[i..<min(i + 500, objs.count)])); i += 500 }
    } catch { return "SEED_ERR save: \(error.localizedDescription)" }
    return "SEED_OK hr=\(nHr) rest=\(nRest) hrv=\(nHrv)"
}

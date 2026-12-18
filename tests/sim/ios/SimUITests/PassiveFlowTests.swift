import XCTest

/// Simulated Apple Watch data in the real Health store -> PulseLens all-day card.
/// Expected values come from tests/sim/watchsim.py PASSIVE (rest 57, SDNN 48).
final class PassiveFlowTests: XCTestCase {
    let out = ProcessInfo.processInfo.environment["SIM_OUT"] ?? NSTemporaryDirectory()

    override func setUp() { continueAfterFailure = false }

    func shot(_ app: XCUIApplication, _ name: String) {
        let s = app.screenshot()
        let a = XCTAttachment(screenshot: s); a.name = name; a.lifetime = .keepAlways; add(a)
        try? s.pngRepresentation.write(to: URL(fileURLWithPath: out).appendingPathComponent("\(name).png"))
    }

    func any(_ app: XCUIApplication, _ labels: [String]) -> XCUIElement {
        app.descendants(matching: .any).matching(NSPredicate(format: "label IN %@", labels)).firstMatch
    }

    /// Taps through Apple's own HealthKit permission sheet ("Turn On All", then "Allow"), in English or Turkish.
    /// The sheet's "Allow" sits in a native navigation bar; the PulseLens page's own button reads "İzin ver"
    /// (lower-case v) inside the web view, so the two are never confused.
    func acceptHealthSheet(_ app: XCUIApplication, _ name: String) -> Bool {
        let turnLabels = ["Turn On All", "Tümünü Aç", "Tümünü Açın", "Tümünü Etkinleştir", "Tümünü aç"]
        let allowLabels = ["Allow", "İzin Ver"]
        let t0 = Date()
        var turned = false, shown = false
        while Date().timeIntervalSince(t0) < 75 {
            let bar = app.navigationBars.firstMatch
            let turnOn = app.descendants(matching: .any).matching(NSPredicate(format: "label IN %@", turnLabels)).firstMatch
            if !shown && (bar.exists || turnOn.exists) {
                sleep(1); shown = true; shot(app, name)
                print("HEALTH SHEET (\(name)) tree:\n\(app.debugDescription)")
            }
            if !turned && turnOn.exists && turnOn.isHittable { turnOn.tap(); turned = true; sleep(1); continue }
            if !turned && shown && Date().timeIntervalSince(t0) > 20 {          // unknown wording: switch every category on
                for sw in app.tables.switches.allElementsBoundByIndex where (sw.value as? String) == "0" { sw.tap() }
                turned = true; continue
            }
            if turned {
                var allow = bar.buttons.matching(NSPredicate(format: "label IN %@", allowLabels)).firstMatch
                if !allow.exists { allow = app.buttons.matching(NSPredicate(format: "label IN %@", allowLabels)).firstMatch }
                if !allow.exists && bar.exists && bar.buttons.count >= 2 { allow = bar.buttons.element(boundBy: bar.buttons.count - 1) }
                if allow.exists && allow.isEnabled {
                    print("TAP \(allow.label)")
                    allow.tap()
                    let t1 = Date()
                    while turnOn.exists && Date().timeIntervalSince(t1) < 10 { usleep(500_000) }
                    return true
                }
            }
            usleep(500_000)
        }
        print("NO HEALTH SHEET (\(name)) tree:\n\(app.debugDescription.split(separator: "\n").filter { !$0.contains("Focused") }.joined(separator: "\n"))")
        print("SPRINGBOARD:\n" + XCUIApplication(bundleIdentifier: "com.apple.springboard").debugDescription.prefix(4000))
        return false
    }

    func reveal(_ app: XCUIApplication, _ el: XCUIElement, timeout: TimeInterval = 20) -> Bool {
        guard el.waitForExistence(timeout: timeout) else { return false }
        var n = 0
        while !el.isHittable && n < 8 { app.webViews.firstMatch.swipeUp(); n += 1 }
        return el.isHittable
    }

    func testHealthKitToAllDayCard() throws {
        // 1. HealthSeeder writes 14 days of simulated watch data. The simulator's Health permission sheet
        //    sometimes times out on a cold simulator, so try up to 3 times.
        let seeder = XCUIApplication()
        seeder.launchArguments = ["-AppleLanguages", "(en)", "-AppleLocale", "en_US"]
        let st = seeder.staticTexts["seedStatus"]
        var seeded = ""
        for attempt in 1...3 {
            seeder.launch()
            let go = seeder.buttons["seedButton"]
            XCTAssertTrue(go.waitForExistence(timeout: 30)); go.tap()
            let sheet = acceptHealthSheet(seeder, "ios-1-saglik-yazma-izni")
            let t0 = Date()
            while (st.label == "SEED_WAIT" || st.label == "SEED_RUNNING") && Date().timeIntervalSince(t0) < 90 { sleep(1) }
            seeded = st.label
            print("SEEDER attempt \(attempt): sheet=\(sheet) \(seeded)")
            if seeded.hasPrefix("SEED_OK") { break }
            seeder.terminate(); sleep(5)
        }
        XCTAssertTrue(seeded.hasPrefix("SEED_OK"), seeded)
        seeder.terminate()

        // 2. PulseLens: onboarding, then the all-day card asks for Health access
        let app = XCUIApplication(bundleIdentifier: "com.feyobas.pulselens")
        app.launchArguments = ["-AppleLanguages", "(tr)", "-AppleLocale", "tr_TR"]
        app.launch()
        let web = app.webViews.firstMatch
        XCTAssertTrue(web.waitForExistence(timeout: 40), "PulseLens web view not shown")
        shot(app, "ios-2-acilis")
        let next = web.buttons["Devam"]
        XCTAssertTrue(reveal(app, next, timeout: 40)); next.tap()
        var box = web.switches.firstMatch
        if !box.waitForExistence(timeout: 5) { box = web.checkBoxes.firstMatch }
        if !box.exists { box = web.staticTexts.matching(NSPredicate(format: "label BEGINSWITH 'Aydınlatma metnini okudum'")).firstMatch }
        XCTAssertTrue(reveal(app, box), "consent checkbox not found"); box.tap()
        let agree = web.buttons["Onaylıyorum, devam et"]
        XCTAssertTrue(reveal(app, agree)); agree.tap()
        let skip = web.buttons["Şimdilik atla"]
        XCTAssertTrue(reveal(app, skip)); skip.tap()
        // The ad choice comes right after setup; this test is about Health, so answer "no ads".
        let noAds = web.buttons["Reklam istemiyorum"]
        if noAds.waitForExistence(timeout: 8) {
            shot(app, "ios-2b-reklam-secimi")
            if reveal(app, noAds, timeout: 2) { noAds.tap() }
        }
        let ask = web.buttons["İzin ver"]
        XCTAssertTrue(reveal(app, ask, timeout: 30), "all-day card did not ask for Health access")
        shot(app, "ios-3-gun-boyu-izin-karti")
        var readOk = false
        for attempt in 1...3 where ask.exists {
            if !ask.isHittable { _ = reveal(app, ask, timeout: 1) }
            ask.tap()
            readOk = acceptHealthSheet(app, "ios-4-saglik-okuma-izni")
            print("READ SHEET attempt \(attempt): \(readOk)")
            if readOk { break }
            sleep(3)
        }
        XCTAssertTrue(readOk, "HealthKit read permission sheet not found")

        // 3. The card fills from HealthKit and shows the personal normal built from the past days
        let restNormal = web.staticTexts.matching(NSPredicate(format: "label MATCHES 'Normalin 5[5-9] atım/dk'")).firstMatch
        let hrvNormal = web.staticTexts.matching(NSPredicate(format: "label MATCHES 'Normalin (4[4-9]|5[0-2]) ms'")).firstMatch
        let todayHr = web.staticTexts.matching(NSPredicate(format: "label CONTAINS 'nabız ölçümüne göre'")).firstMatch
        let found = restNormal.waitForExistence(timeout: 40)
        _ = reveal(app, restNormal, timeout: 1)
        shot(app, "ios-5-gun-boyu-karti")
        if !found {
            print("CARD TEXTS: " + web.staticTexts.allElementsBoundByIndex.prefix(80).map { $0.label }.joined(separator: " | "))
        }
        XCTAssertTrue(found, "resting heart rate personal normal (57) not shown")
        XCTAssertTrue(hrvNormal.exists, "HRV (SDNN) personal normal (48) not shown")
        XCTAssertTrue(todayHr.exists, "today's heart rate readings not used")
        XCTAssertTrue(web.staticTexts["HRV (SDNN)"].exists, "card should label Apple's HRV as SDNN")
        print("CARD OK: \(restNormal.label) · \(hrvNormal.label) · \(todayHr.label)")
    }
}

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

    /// Taps through Apple's own HealthKit permission sheet (in any language). The sheet is a native table with a
    /// navigation bar ("Don't Allow" / "Allow"); the PulseLens web view has neither, so its own "İzin ver" button
    /// is never mistaken for the sheet's.
    func acceptHealthSheet(_ app: XCUIApplication, _ name: String) -> Bool {
        let bar = app.navigationBars.firstMatch, table = app.tables.firstMatch
        let t00 = Date()
        while !bar.exists && !table.exists && Date().timeIntervalSince(t00) < 30 { usleep(500_000) }
        guard bar.exists || table.exists else {
            print("NO HEALTH SHEET. Tree:\n" + app.debugDescription.prefix(6000)); return false
        }
        sleep(1)
        shot(app, name)
        print("HEALTH SHEET (\(name)):\n" + app.debugDescription.split(separator: "\n").filter {
            $0.contains("Button") || $0.contains("Switch") || $0.contains("Cell") || $0.contains("StaticText") || $0.contains("NavigationBar") }
            .prefix(60).joined(separator: "\n"))
        let turnOn = app.tables.descendants(matching: .any).matching(NSPredicate(format:
            "label IN %@", ["Turn On All", "Tümünü Aç", "Tümünü Açın", "Tümünü Etkinleştir", "Tümüne İzin Ver"])).firstMatch
        if turnOn.exists { turnOn.tap() }
        else if app.tables.cells.count > 0 && app.tables.switches.count == 0 { app.tables.cells.element(boundBy: 0).tap() }
        for sw in app.tables.switches.allElementsBoundByIndex where (sw.value as? String) == "0" { sw.tap() }
        let btns = bar.exists ? bar.buttons.allElementsBoundByIndex
                              : app.buttons.matching(NSPredicate(format: "label IN %@", ["Allow", "İzin Ver"])).allElementsBoundByIndex
        guard let allow = btns.first(where: { ["Allow", "İzin Ver", "İzin ver"].contains($0.label) }) ?? btns.last else { return false }
        let t0 = Date()
        while !allow.isEnabled && Date().timeIntervalSince(t0) < 10 { usleep(300_000) }
        print("TAP \(allow.label) enabled=\(allow.isEnabled)")
        allow.tap()
        let t1 = Date()
        while (bar.exists || table.exists) && Date().timeIntervalSince(t1) < 10 { usleep(500_000) }
        return !(bar.exists || table.exists)
    }

    func reveal(_ app: XCUIApplication, _ el: XCUIElement, timeout: TimeInterval = 20) -> Bool {
        guard el.waitForExistence(timeout: timeout) else { return false }
        var n = 0
        while !el.isHittable && n < 8 { app.webViews.firstMatch.swipeUp(); n += 1 }
        return el.isHittable
    }

    func testHealthKitToAllDayCard() throws {
        // 1. HealthSeeder writes 14 days of simulated watch data
        let seeder = XCUIApplication()
        seeder.launchArguments = ["-AppleLanguages", "(en)", "-AppleLocale", "en_US"]
        seeder.launch()
        XCTAssertTrue(acceptHealthSheet(seeder, "ios-1-saglik-yazma-izni"), "HealthKit write permission sheet not found")
        let st = seeder.staticTexts["seedStatus"]
        let ok = NSPredicate(format: "label BEGINSWITH 'SEED_'  AND NOT (label == 'SEED_WAIT')")
        expectation(for: ok, evaluatedWith: st)
        waitForExpectations(timeout: 60)
        print("SEEDER: \(st.label)")
        XCTAssertTrue(st.label.hasPrefix("SEED_OK"), st.label)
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
        let ask = web.buttons["İzin ver"]
        XCTAssertTrue(reveal(app, ask, timeout: 30), "all-day card did not ask for Health access")
        shot(app, "ios-3-gun-boyu-izin-karti")
        ask.tap()
        XCTAssertTrue(acceptHealthSheet(app, "ios-4-saglik-okuma-izni"), "HealthKit read permission sheet not found")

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

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import java.time.YearMonth;
import java.util.Map;

/**
 * A tiny test runner, so the tests run with plain javac and java and no JUnit download.
 * Each test is a method. If anything is wrong it throws, and the runner counts it as a fail.
 */
public class ExpenseTrackerTest {
    private static int passed = 0;
    private static int failed = 0;

    public static void main(String[] args) {
        run("adds up the total", ExpenseTrackerTest::addsUpTheTotal);
        run("totals by category", ExpenseTrackerTest::totalsByCategory);
        run("treats food and FOOD as one category", ExpenseTrackerTest::categoryIgnoresCase);
        run("totals for one month only", ExpenseTrackerTest::totalsForOneMonth);
        run("rejects a zero or negative amount", ExpenseTrackerTest::rejectsBadAmount);
        run("rejects commas in the note", ExpenseTrackerTest::rejectsCommas);
        run("deletes by list number", ExpenseTrackerTest::deletesByNumber);
        run("saves and loads the same expenses", ExpenseTrackerTest::savesAndLoads);
        run("missing file means no expenses", ExpenseTrackerTest::missingFileIsEmpty);
        run("bad line in the file gives its line number", ExpenseTrackerTest::badLineGivesLineNumber);

        System.out.println();
        System.out.println(passed + " passed, " + failed + " failed");
        if (failed > 0) {
            System.exit(1);
        }
    }

    // ---- tests ----

    static void addsUpTheTotal() {
        ExpenseTracker tracker = sampleTracker();
        assertClose(1950.0, tracker.total());
    }

    static void totalsByCategory() {
        Map<String, Double> totals = sampleTracker().totalsByCategory();
        assertEquals(3, totals.size());
        assertClose(650.0, totals.get("Food"));
        assertClose(300.0, totals.get("Transport"));
        assertClose(1000.0, totals.get("Books"));
    }

    static void categoryIgnoresCase() {
        ExpenseTracker tracker = new ExpenseTracker();
        tracker.add(new Expense(LocalDate.of(2026, 12, 1), "food", 100, ""));
        tracker.add(new Expense(LocalDate.of(2026, 12, 2), "FOOD", 50, ""));
        Map<String, Double> totals = tracker.totalsByCategory();
        assertEquals(1, totals.size());
        assertClose(150.0, totals.get("Food"));
    }

    static void totalsForOneMonth() {
        ExpenseTracker tracker = sampleTracker();
        tracker.add(new Expense(LocalDate.of(2026, 11, 30), "Food", 999, "last month"));
        Map<String, Double> december = tracker.totalsByCategory(YearMonth.of(2026, 12));
        assertClose(650.0, december.get("Food"));
        Map<String, Double> november = tracker.totalsByCategory(YearMonth.of(2026, 11));
        assertEquals(1, november.size());
        assertClose(999.0, november.get("Food"));
    }

    static void rejectsBadAmount() {
        assertThrows(() -> new Expense(LocalDate.now(), "Food", 0, ""));
        assertThrows(() -> new Expense(LocalDate.now(), "Food", -20, ""));
    }

    static void rejectsCommas() {
        assertThrows(() -> new Expense(LocalDate.now(), "Food", 100, "tea, biscuits"));
    }

    static void deletesByNumber() {
        ExpenseTracker tracker = sampleTracker();
        Expense removed = tracker.remove(1);
        assertEquals("Lunch", removed.getNote());
        assertEquals(3, tracker.getExpenses().size());
        assertThrows(() -> tracker.remove(10));
    }

    static void savesAndLoads() throws IOException {
        Path file = Files.createTempFile("expenses", ".csv");
        try {
            ExpenseTracker original = sampleTracker();
            original.save(file);
            ExpenseTracker loaded = ExpenseTracker.load(file);
            assertEquals(original.getExpenses().size(), loaded.getExpenses().size());
            assertEquals(original.totalsByCategory(), loaded.totalsByCategory());
            assertEquals("Bus to campus", loaded.getExpenses().get(1).getNote());
        } finally {
            Files.deleteIfExists(file);
        }
    }

    static void missingFileIsEmpty() throws IOException {
        Path file = Path.of("this-file-does-not-exist.csv");
        assertEquals(0, ExpenseTracker.load(file).getExpenses().size());
    }

    static void badLineGivesLineNumber() throws IOException {
        Path file = Files.createTempFile("expenses", ".csv");
        try {
            Files.writeString(file, ExpenseTracker.HEADER + "\n2026-12-01,Food,100,ok\n2026-12-02,Food,abc,bad\n");
            try {
                ExpenseTracker.load(file);
                throw new AssertionError("Expected an error for the bad line");
            } catch (IOException e) {
                assertTrue(e.getMessage().contains("Line 3"), "message names line 3: " + e.getMessage());
            }
        } finally {
            Files.deleteIfExists(file);
        }
    }

    // ---- helpers ----

    static ExpenseTracker sampleTracker() {
        ExpenseTracker tracker = new ExpenseTracker();
        tracker.add(new Expense(LocalDate.of(2026, 12, 1), "Food", 450, "Lunch"));
        tracker.add(new Expense(LocalDate.of(2026, 12, 2), "Transport", 300, "Bus to campus"));
        tracker.add(new Expense(LocalDate.of(2026, 12, 3), "Books", 1000, "Java book"));
        tracker.add(new Expense(LocalDate.of(2026, 12, 4), "Food", 200, "Chai"));
        return tracker;
    }

    interface Test {
        void run() throws Exception;
    }

    static void run(String name, Test test) {
        try {
            test.run();
            passed++;
            System.out.println("PASS  " + name);
        } catch (Throwable e) {
            failed++;
            System.out.println("FAIL  " + name + ": " + e.getMessage());
        }
    }

    static void assertEquals(Object expected, Object actual) {
        if (!expected.equals(actual)) {
            throw new AssertionError("expected " + expected + " but got " + actual);
        }
    }

    static void assertClose(double expected, Double actual) {
        if (actual == null || Math.abs(expected - actual) > 0.001) {
            throw new AssertionError("expected " + expected + " but got " + actual);
        }
    }

    static void assertTrue(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    static void assertThrows(Runnable code) {
        try {
            code.run();
        } catch (IllegalArgumentException e) {
            return;
        }
        throw new AssertionError("expected an IllegalArgumentException");
    }
}

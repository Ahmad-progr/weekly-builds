import java.io.BufferedReader;
import java.io.FileReader;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.YearMonth;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Keeps a list of expenses, saves it to a CSV file, and adds things up.
 */
public class ExpenseTracker {
    static final String HEADER = "date,category,amount,note";

    private final ArrayList<Expense> expenses = new ArrayList<>();

    public void add(Expense expense) {
        expenses.add(expense);
    }

    /** Removes the expense at a 1-based position, the way it is numbered in the list. */
    public Expense remove(int position) {
        if (position < 1 || position > expenses.size()) {
            throw new IllegalArgumentException("No expense number " + position);
        }
        return expenses.remove(position - 1);
    }

    public List<Expense> getExpenses() {
        return new ArrayList<>(expenses);
    }

    /** Everything spent, across all categories. */
    public double total() {
        double sum = 0;
        for (Expense expense : expenses) {
            sum += expense.getAmount();
        }
        return sum;
    }

    /** Total for each category, in alphabetical order. */
    public Map<String, Double> totalsByCategory() {
        Map<String, Double> totals = new TreeMap<>();
        for (Expense expense : expenses) {
            totals.merge(expense.getCategory(), expense.getAmount(), Double::sum);
        }
        return totals;
    }

    /** Same as totalsByCategory, but only for one month, such as 2026-12. */
    public Map<String, Double> totalsByCategory(YearMonth month) {
        Map<String, Double> totals = new TreeMap<>();
        for (Expense expense : expenses) {
            if (YearMonth.from(expense.getDate()).equals(month)) {
                totals.merge(expense.getCategory(), expense.getAmount(), Double::sum);
            }
        }
        return totals;
    }

    /** Writes every expense to the file, one per line, under a header row. */
    public void save(Path file) throws IOException {
        try (PrintWriter writer = new PrintWriter(new FileWriter(file.toFile()))) {
            writer.println(HEADER);
            for (Expense expense : expenses) {
                writer.println(expense.toCsvLine());
            }
        }
    }

    /** Reads expenses from a CSV file. A missing file just means no expenses yet. */
    public static ExpenseTracker load(Path file) throws IOException {
        ExpenseTracker tracker = new ExpenseTracker();
        if (!Files.exists(file)) {
            return tracker;
        }
        try (BufferedReader reader = new BufferedReader(new FileReader(file.toFile()))) {
            String line;
            int lineNumber = 0;
            while ((line = reader.readLine()) != null) {
                lineNumber++;
                if (line.isBlank() || line.equals(HEADER)) {
                    continue;
                }
                try {
                    tracker.add(Expense.fromCsvLine(line));
                } catch (RuntimeException e) {
                    throw new IOException("Line " + lineNumber + " of " + file + ": " + e.getMessage());
                }
            }
        }
        return tracker;
    }
}

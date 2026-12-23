import java.time.LocalDate;

/**
 * One thing I spent money on: when, what kind of spending, how much, and a short note.
 */
public class Expense {
    private final LocalDate date;
    private final String category;
    private final double amount;
    private final String note;

    public Expense(LocalDate date, String category, double amount, String note) {
        if (date == null) {
            throw new IllegalArgumentException("Date is required");
        }
        if (category == null || category.isBlank()) {
            throw new IllegalArgumentException("Category is required");
        }
        if (amount <= 0) {
            throw new IllegalArgumentException("Amount must be more than 0");
        }
        if (note == null) {
            note = "";
        }
        if (category.contains(",") || note.contains(",")) {
            throw new IllegalArgumentException("Category and note can't contain commas");
        }
        this.date = date;
        this.category = capitalize(category.trim());
        this.amount = amount;
        this.note = note.trim();
    }

    public LocalDate getDate() {
        return date;
    }

    public String getCategory() {
        return category;
    }

    public double getAmount() {
        return amount;
    }

    public String getNote() {
        return note;
    }

    /** One line of the CSV file, for example: 2026-12-21,Food,450.00,Lunch at cafe */
    public String toCsvLine() {
        return date + "," + category + "," + String.format("%.2f", amount) + "," + note;
    }

    /** The opposite of toCsvLine: turns one CSV line back into an Expense. */
    public static Expense fromCsvLine(String line) {
        String[] parts = line.split(",", -1);
        if (parts.length < 3 || parts.length > 4) {
            throw new IllegalArgumentException("Expected date,category,amount,note but got: " + line);
        }
        LocalDate date = LocalDate.parse(parts[0].trim());
        double amount = Double.parseDouble(parts[2].trim());
        String note = parts.length == 4 ? parts[3] : "";
        return new Expense(date, parts[1], amount, note);
    }

    /** "food" and "FOOD" both become "Food", so they add up as one category. */
    private static String capitalize(String word) {
        String lower = word.toLowerCase();
        return Character.toUpperCase(lower.charAt(0)) + lower.substring(1);
    }

    @Override
    public String toString() {
        return String.format("%s  %-14s Rs %10.2f  %s", date, category, amount, note);
    }
}

import java.io.IOException;
import java.nio.file.Path;
import java.time.LocalDate;
import java.time.YearMonth;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Map;
import java.util.Scanner;

/**
 * The menu you see in the terminal. Run it with: java -cp out Main expenses.csv
 */
public class Main {
    public static void main(String[] args) {
        Path file = Path.of(args.length > 0 ? args[0] : "expenses.csv");
        ExpenseTracker tracker;
        try {
            tracker = ExpenseTracker.load(file);
        } catch (IOException e) {
            System.out.println("Couldn't read " + file + ": " + e.getMessage());
            return;
        }
        System.out.println("Expense tracker (" + tracker.getExpenses().size() + " expenses in " + file + ")");

        Scanner scanner = new Scanner(System.in);
        while (true) {
            System.out.println();
            System.out.println("1. Add an expense");
            System.out.println("2. List expenses");
            System.out.println("3. Totals by category");
            System.out.println("4. Delete an expense");
            System.out.println("5. Quit");
            System.out.print("Choose: ");
            if (!scanner.hasNextLine()) {
                break;
            }
            String choice = scanner.nextLine().trim();
            try {
                switch (choice) {
                    case "1" -> addExpense(scanner, tracker, file);
                    case "2" -> listExpenses(tracker);
                    case "3" -> showTotals(scanner, tracker);
                    case "4" -> deleteExpense(scanner, tracker, file);
                    case "5" -> {
                        System.out.println("Bye!");
                        return;
                    }
                    default -> System.out.println("Please type a number from 1 to 5.");
                }
            } catch (IOException e) {
                System.out.println("Couldn't save to " + file + ": " + e.getMessage());
            }
        }
    }

    private static void addExpense(Scanner scanner, ExpenseTracker tracker, Path file) throws IOException {
        System.out.print("Date (YYYY-MM-DD, blank for today): ");
        String dateText = scanner.nextLine().trim();
        System.out.print("Category (for example Food, Transport, Books): ");
        String category = scanner.nextLine();
        System.out.print("Amount in Rs: ");
        String amountText = scanner.nextLine().trim();
        System.out.print("Note (optional): ");
        String note = scanner.nextLine();

        try {
            LocalDate date = dateText.isEmpty() ? LocalDate.now() : LocalDate.parse(dateText);
            double amount = Double.parseDouble(amountText);
            Expense expense = new Expense(date, category, amount, note);
            tracker.add(expense);
            tracker.save(file);
            System.out.println("Saved: " + expense);
        } catch (DateTimeParseException e) {
            System.out.println("That date doesn't look right. Use YYYY-MM-DD, like 2026-12-23.");
        } catch (NumberFormatException e) {
            System.out.println("The amount has to be a number, like 450 or 99.50.");
        } catch (IllegalArgumentException e) {
            System.out.println(e.getMessage());
        }
    }

    private static void listExpenses(ExpenseTracker tracker) {
        List<Expense> expenses = tracker.getExpenses();
        if (expenses.isEmpty()) {
            System.out.println("No expenses yet.");
            return;
        }
        for (int i = 0; i < expenses.size(); i++) {
            System.out.printf("%3d. %s%n", i + 1, expenses.get(i));
        }
        System.out.printf("Total: Rs %.2f%n", tracker.total());
    }

    private static void showTotals(Scanner scanner, ExpenseTracker tracker) {
        System.out.print("Month (YYYY-MM, blank for all time): ");
        String monthText = scanner.nextLine().trim();
        Map<String, Double> totals;
        try {
            totals = monthText.isEmpty()
                    ? tracker.totalsByCategory()
                    : tracker.totalsByCategory(YearMonth.parse(monthText));
        } catch (DateTimeParseException e) {
            System.out.println("Use YYYY-MM, like 2026-12.");
            return;
        }
        if (totals.isEmpty()) {
            System.out.println("Nothing spent in that period.");
            return;
        }
        double sum = 0;
        for (Map.Entry<String, Double> entry : totals.entrySet()) {
            System.out.printf("%-14s Rs %10.2f%n", entry.getKey(), entry.getValue());
            sum += entry.getValue();
        }
        System.out.printf("%-14s Rs %10.2f%n", "Total", sum);
    }

    private static void deleteExpense(Scanner scanner, ExpenseTracker tracker, Path file) throws IOException {
        listExpenses(tracker);
        if (tracker.getExpenses().isEmpty()) {
            return;
        }
        System.out.print("Number to delete: ");
        try {
            int position = Integer.parseInt(scanner.nextLine().trim());
            Expense removed = tracker.remove(position);
            tracker.save(file);
            System.out.println("Deleted: " + removed);
        } catch (NumberFormatException e) {
            System.out.println("Please type the expense's number from the list.");
        } catch (IllegalArgumentException e) {
            System.out.println(e.getMessage());
        }
    }
}

DATA_FILE = "pakistan_air_quality.csv"
MY_FILE = "my_readings.csv"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
CATEGORIES = ["Good", "Moderate", "Sensitive", "Unhealthy", "Very Unhealthy", "Hazardous"]

WIDTH = 60

dates = []
cities = []
values = []


def load_file(name):
    file = open(name, "r")
    for line in file:
        parts = line.strip().split(",")
        if len(parts) == 3 and parts[0] != "date":
            dates.append(parts[0])
            cities.append(parts[1])
            values.append(float(parts[2]))
    file.close()


def print_title(text):
    print("=" * WIDTH)
    print(text.center(WIDTH))
    print("=" * WIDTH)


def nice_date(date):
    return date[8:10] + " " + MONTHS[int(date[5:7]) - 1] + " " + date[0:4]


def read_number(question, smallest, largest):
    while True:
        text = input(question).strip()
        if text.replace(".", "", 1).isdigit():
            number = float(text)
            if number >= smallest and number <= largest:
                return number
        print("  ! Please type a number from", smallest, "to", largest)


def read_date():
    days_in_month = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    year = int(read_number("  Year: ", 2025, 2030))
    month = int(read_number("  Month (1 to 12): ", 1, 12))
    day = int(read_number("  Day: ", 1, days_in_month[month - 1]))
    return str(year) + "-" + str(month).zfill(2) + "-" + str(day).zfill(2)


def city_list():
    names = []
    for city in cities:
        if city not in names:
            names.append(city)
    return names


def choose_city():
    while True:
        word = input("  City name (or press Enter to see all): ").strip().lower()
        matches = []
        for city in city_list():
            if city.lower() == word:
                print()
                return city
            if word in city.lower():
                matches.append(city)
        if len(matches) == 1:
            print()
            return matches[0]
        elif len(matches) == 0:
            print("  ! No city found with that name.")
        else:
            print("  Choose one of these:")
            for city in matches:
                print("    - " + city)


def get_aqi(pm25):
    pm_low = [0, 9.1, 35.5, 55.5, 125.5, 225.5]
    pm_high = [9, 35.4, 55.4, 125.4, 225.4, 325.4]
    aqi_low = [0, 51, 101, 151, 201, 301]
    aqi_high = [50, 100, 150, 200, 300, 500]
    pm25 = int(pm25 * 10) / 10
    row = 0
    while row < 5 and pm25 > pm_high[row]:
        row = row + 1
    part = (pm25 - pm_low[row]) / (pm_high[row] - pm_low[row])
    return round(aqi_low[row] + part * (aqi_high[row] - aqi_low[row]))


def get_category(aqi):
    if aqi <= 50:
        return "Good"
    elif aqi <= 100:
        return "Moderate"
    elif aqi <= 150:
        return "Sensitive"
    elif aqi <= 200:
        return "Unhealthy"
    elif aqi <= 300:
        return "Very Unhealthy"
    else:
        return "Hazardous"


def get_advice(aqi):
    if aqi <= 100:
        return "Safe for most people to go outside."
    elif aqi <= 150:
        return "Children, elderly and asthma patients should limit time outside."
    elif aqi <= 200:
        return "Wear a mask and avoid heavy exercise outside."
    else:
        return "Stay indoors and keep the windows closed."


def make_summary(city):
    total = 0
    count = 0
    unhealthy = 0
    highest = -1
    lowest = -1
    category_count = [0, 0, 0, 0, 0, 0]
    for i in range(len(dates)):
        if cities[i] == city:
            total = total + values[i]
            count = count + 1
            if highest == -1 or values[i] > values[highest]:
                highest = i
            if lowest == -1 or values[i] < values[lowest]:
                lowest = i
            aqi = get_aqi(values[i])
            if aqi > 150:
                unhealthy = unhealthy + 1
            place = CATEGORIES.index(get_category(aqi))
            category_count[place] = category_count[place] + 1

    average = total / count
    lines = []
    lines.append("=" * WIDTH)
    lines.append(("AIR QUALITY REPORT: " + city.upper()).center(WIDTH))
    lines.append("=" * WIDTH)
    lines.append("  Days recorded      : " + str(count))
    lines.append("  Average PM2.5      : " + str(round(average, 1)))
    lines.append("  AQI at the average : " + str(get_aqi(average))
                 + " (" + get_category(get_aqi(average)) + ")")
    lines.append("  Worst day          : " + nice_date(dates[highest])
                 + " (AQI " + str(get_aqi(values[highest])) + ")")
    lines.append("  Cleanest day       : " + nice_date(dates[lowest])
                 + " (AQI " + str(get_aqi(values[lowest])) + ")")
    lines.append("  Unhealthy or worse : " + str(round(unhealthy / count * 100)) + "% of days")
    lines.append("-" * WIDTH)
    lines.append("  " + "CATEGORY".ljust(16) + "DAYS".rjust(5) + "SHARE".rjust(8))
    lines.append("-" * WIDTH)
    for i in range(len(CATEGORIES)):
        percent = round(category_count[i] / count * 100)
        bar = "#" * (percent // 2)
        lines.append("  " + CATEGORIES[i].ljust(16) + str(category_count[i]).rjust(5)
                     + (str(percent) + "%").rjust(8) + "   " + bar)
    lines.append("=" * WIDTH)
    return lines


def show_summary():
    for line in make_summary(choose_city()):
        print(line)


def show_months():
    city = choose_city()
    totals = [0] * 12
    counts = [0] * 12
    for i in range(len(dates)):
        if cities[i] == city:
            month = int(dates[i][5:7]) - 1
            totals[month] = totals[month] + values[i]
            counts[month] = counts[month] + 1
    print_title("AIR QUALITY BY MONTH: " + city.upper())
    print("  " + "MONTH".ljust(7) + "PM2.5".rjust(5) + "AQI".rjust(6) + "   CATEGORY")
    print("-" * WIDTH)
    for m in range(12):
        if counts[m] == 0:
            print("  " + MONTHS[m].ljust(7) + "no data")
        else:
            average = totals[m] / counts[m]
            aqi = get_aqi(average)
            print("  " + MONTHS[m].ljust(7) + str(round(average)).rjust(5) + str(aqi).rjust(6)
                  + "   " + get_category(aqi).ljust(16) + "#" * (aqi // 20))
    print("=" * WIDTH)


def find_date():
    city = choose_city()
    date = read_date()
    print()
    print_title(city.upper() + " ON " + nice_date(date).upper())
    found = False
    for i in range(len(dates)):
        if cities[i] == city and dates[i] == date:
            aqi = get_aqi(values[i])
            print("  AQI      : " + str(aqi) + " (PM2.5: " + str(values[i]) + ")")
            print("  Category : " + get_category(aqi))
            print("  Advice   : " + get_advice(aqi))
            found = True
    if not found:
        print("  No reading for this date.")
    print("=" * WIDTH)


def show_worst_days():
    city = choose_city()
    used = []
    print_title("TEN WORST DAYS: " + city.upper())
    print("  " + "NO.".ljust(6) + "DATE".ljust(14) + "PM2.5".rjust(6) + "AQI".rjust(6)
          + "   CATEGORY")
    print("-" * WIDTH)
    for number in range(1, 11):
        worst = -1
        for i in range(len(dates)):
            if cities[i] == city and i not in used:
                if worst == -1 or values[i] > values[worst]:
                    worst = i
        if worst != -1:
            used.append(worst)
            aqi = get_aqi(values[worst])
            print("  " + (str(number) + ".").ljust(6) + nice_date(dates[worst]).ljust(14)
                  + str(values[worst]).rjust(6) + str(aqi).rjust(6) + "   " + get_category(aqi))
    print("=" * WIDTH)


def add_reading():
    print_title("ADD A NEW READING")
    city = input("  City: ").strip().title()
    if city == "" or "," in city:
        print("  ! Please type a city name without commas.")
        return
    date = read_date()
    for i in range(len(dates)):
        if dates[i] == date and cities[i] == city:
            print("  ! There is already a reading for " + city + " on " + nice_date(date))
            return
    pm25 = read_number("  PM2.5 value: ", 0, 2000)
    file = open(MY_FILE, "a")
    file.write(date + "," + city + "," + str(pm25) + "\n")
    file.close()
    dates.append(date)
    cities.append(city)
    values.append(pm25)
    print("-" * WIDTH)
    print("  Saved    : " + city + ", " + nice_date(date))
    print("  AQI      : " + str(get_aqi(pm25)))
    print("  Category : " + get_category(get_aqi(pm25)))
    print("  Advice   : " + get_advice(get_aqi(pm25)))
    print("=" * WIDTH)


def save_report():
    city = choose_city()
    name = city + "_report.txt"
    file = open(name, "w")
    for line in make_summary(city):
        file.write(line + "\n")
    file.close()
    print("  Report saved as " + name)


def show_menu():
    line = "+" + "-" * (WIDTH - 2) + "+"
    left = ["1. City summary", "2. Month by month", "3. Find a date", "4. Ten worst days"]
    right = ["5. Add a new reading", "6. Save a city report", "7. Exit", ""]
    print()
    print(line)
    print("|" + "MAIN MENU".center(WIDTH - 2) + "|")
    print(line)
    for i in range(4):
        print("|   " + left[i].ljust(28) + right[i].ljust(WIDTH - 33) + "|")
    print(line)


def main():
    try:
        load_file(DATA_FILE)
    except FileNotFoundError:
        print("Cannot find", DATA_FILE)
        print("Put it in the same folder as this program and run it from that folder.")
        return
    file = open(MY_FILE, "a")
    file.close()
    load_file(MY_FILE)

    print_title("DAILY AQI TRACKER")
    print("  Daily readings : " + str(len(dates)))
    print("  Cities         : " + str(len(city_list())))
    print("  Latest reading : " + nice_date(max(dates)))
    while True:
        show_menu()
        choice = input("  Choose 1 to 7: ").strip()
        print()
        if choice == "7":
            print("  Goodbye. Stay safe!")
            break
        if choice == "1":
            show_summary()
        elif choice == "2":
            show_months()
        elif choice == "3":
            find_date()
        elif choice == "4":
            show_worst_days()
        elif choice == "5":
            add_reading()
        elif choice == "6":
            save_report()
        else:
            print("  ! Please choose a number from 1 to 7.")
        input("  Press Enter to go back to the menu ")


main()

import sqlite3

DB_FILE = "data/traficar.db"

def show_database_stats():
    """Wyświetl podstawowe statystyki zgromadzonych danych."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM car_readings")
    total = cursor.fetchone()[0]
    print(f"Liczba wszystkich zapisanych odczytów: {total}")

    cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM car_readings")
    min_date, max_date = cursor.fetchone()
    print(f"Pierwszy odczyt: {min_date}")
    print(f"Ostatni odczyt: {max_date}")

    cursor.execute("SELECT COUNT(DISTINCT car_id) FROM car_readings")
    unique_cars = cursor.fetchone()[0]
    print(f"Liczba unikalnych samochodów: {unique_cars}")

    conn.close()

def analyze_fuel_consumption():
    """Analiza zużycia paliwa na podstawie zebranych odczytów."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT car_id, COUNT(*) as cnt
        FROM car_readings
        GROUP BY car_id
        HAVING cnt > 1
    """)
    cars_with_data = cursor.fetchall()
    print(f"\nSamochody z wieloma odczytami: {len(cars_with_data)}")

    consumption_events = []  # lista zdarzeń zużycia paliwa

    for car_id, _ in cars_with_data:
        cursor.execute("""
            SELECT timestamp, fuel, available
            FROM car_readings
            WHERE car_id = ?
            ORDER BY timestamp
        """, (car_id,))
        readings = cursor.fetchall()

        for i in range(len(readings) - 1):
            prev_ts, prev_fuel, prev_available = readings[i]
            curr_ts, curr_fuel, curr_available = readings[i + 1]

            # TODO:
            # 1. Sprawdź, czy poprzedni odczyt dotyczył auta dostępnego (prev_available == 1).
            # 2. Oblicz różnicę paliwa: delta = prev_fuel - curr_fuel.
            # 3. Jeśli delta > 0.1 (paliwo spadło o więcej niż 0.1%), uznaj to za zdarzenie zużycia paliwa.
            # 4. Dodaj słownik do consumption_events, np.:
            #    {
            #        "car_id": car_id,
            #        "delta": delta,
            #        "from": prev_ts,
            #        "to": curr_ts,
            #    }
            pass

    conn.close()

    # TODO:
    # 1. Wyznacz liczbę wszystkich zdarzeń zużycia paliwa (len(consumption_events)).
    # 2. Wyznacz liczbę unikalnych samochodów, które miały co najmniej jedno zdarzenie
    #    (np. zbiór car_id z consumption_events).
    # 3. Wypisz podsumowanie na konsoli:
    #    - liczba zdarzeń,
    #    - liczba samochodów, które były w ruchu,
    #    - np. kilka pierwszych zdarzeń jako przykłady.

if __name__ == "__main__":
    try:
        show_database_stats()
        analyze_fuel_consumption()
    except sqlite3.OperationalError as e:
        print(f"Błąd: {e}")
        print("Upewnij się, że najpierw zebrałeś dane "
              "uruchamiając monitor_traficar.py (np. przez GitHub Actions) "
              "wielokrotnie w czasie.")


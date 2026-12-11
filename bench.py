import subprocess
import sys
import csv

# Размеры из lab.json
SIZES = [5000, 10000, 20000, 40000, 80000]
METHODS = ["sort", "heap", "select"]
K_VALUES = ["10", "n_10"] # k = 10 и k = n/10

def run_bench():
    results = []
    
    for k_type in K_VALUES:
        for n in SIZES:
            print(f"Генерация данных для n={n}, k={k_type}...", file=sys.stderr)
            k_val = "10" if k_type == "10" else str(n // 10)
            
            # Запускаем gen.py для создания файла
            with open("bench_input.txt", "w") as f:
                subprocess.run(["python3", "gen.py", str(n), "42", "--queries", "20", "--k", k_val], stdout=f)
            
            for method in METHODS:
                print(f"  Замер {method}...", file=sys.stderr)
                # Запускаем main.py с флагом --bench
                # В stderr main.py выведет "N method time"
                proc = subprocess.run(
                    ["python3", "main.py", "--method", method, "--bench", "bench_input.txt", "bench_out.txt"],
                    capture_output=True, text=True
                )
                
                # Парсим вывод stderr (там строки вида "10000 sort 0.123")
                for line in proc.stderr.strip().split("\n"):
                    if line and not line.startswith("Генерация") and not line.startswith("  Замер"):
                        parts = line.split()
                        if len(parts) == 3:
                            try:
                                n_val, m_val, t_val = parts[0], parts[1], float(parts[2])
                                results.append({
                                    "k_type": k_type,
                                    "n": n_val,
                                    "method": m_val,
                                    "time": t_val
                                })
                            except ValueError:
                                pass

    # Сохраняем в CSV
    with open("bench_r3_results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["k_type", "n", "method", "time"])
        writer.writeheader()
        writer.writerows(results)
    
    print("\nГотово! Результаты в bench_r3_results.csv", file=sys.stderr)

if __name__ == "__main__":
    run_bench()
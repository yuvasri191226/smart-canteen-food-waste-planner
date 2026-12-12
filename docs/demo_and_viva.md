# 4 minute demo
1. (30s) Problem and "synthetic data" statement
2. (45s) Data Check: cleaning log, sold-out days
3. (60s) Overview and Prep Sheet: quantity, range, why, override with reason
4. (60s) AT-02: switch event on/off. AT-03: What-if penalty slider
5. (45s) Analytics: baseline vs model, limitations

# Viva answers (understand them, do not memorise)
- Why no random split? Future rows would leak into training.
- Why is sold-out sales not demand? Customers who came later were not counted.
- Why MAE? It is in plates, so easy to explain.
- Why not always prepare the forecast? Waste and shortage cost differ per item.
- What is lag_week? Demand on the previous same weekday.
- Files to read first: features.py, train.py, decide.py.

"""Generate data -> check -> train -> figures. Run: python run_all.py"""
from src import generate, validate, train, report

if __name__ == "__main__":
    generate.generate()
    df, log = validate.run()
    bundle, results = train.train(df)
    report.figures(df)
    report.simulate(df, bundle)
    print(f"{len(df)} rows, {len(log)} data issues fixed, chosen model: {bundle['name']}")
    print(results.to_string(index=False))

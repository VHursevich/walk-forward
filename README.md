# Walk-forward validation

A forecast made on Friday might use a label that only arrives on Monday. Leave a gap between the last training row and the first validation row to keep that information out of training.

```python
from windows import splits
for train, valid in splits(16, 6, 3, gap=2, step=3, expanding=False):
    print(train, valid)
```

This yields training rows 0–5, then validation rows 8–10. The next fold slides forward by three. Inputs must be ordered and evenly spaced. An incomplete final horizon is discarded. Use `expanding=True` to retain the entire training prefix.

Run `python3 -m unittest -v` to exercise both window policies.

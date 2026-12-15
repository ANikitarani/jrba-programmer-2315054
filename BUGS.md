# Billing Bugs Fixed

| # | Function | What goes wrong | Cause in code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | `round_up_kg` | Fractional weights were truncated instead of rounded up. | `int(weight_kg)` discarded the fraction. | Use `math.ceil` and keep the minimum at 1. | A failing pytest test for `2.3` expected `3`. |
| 2 | `chargeable_weight` | The function chose the smaller actual or volumetric weight. | `min(actual_kg, volumetric)` was used. | Use `max(actual_kg, volumetric)` before rounding. | A failing pytest test showed that volumetric weight 4.8 was incorrectly replaced by actual weight 2. |
| 3 | `parse_amount` | Amounts with `Rs` and commas raised `ValueError`. | Only `Rs` was removed; commas remained in the text passed to `int`. | Remove both `Rs` and commas before converting to an integer. | A failing pytest test for `"Rs 1,250"` raised a traceback. |
| 4 | `discount_percent` | Exact threshold amounts received no discount. | The comparisons used `>` instead of `>=`. | Use inclusive `>=` comparisons. | A failing pytest test for `5000` and `20000` returned 0. |
| 5 | `add_line` | Calls without a list reused the same mutable default list. | `lines=[]` was created once at function definition time. | Use `lines=None` and create a new list inside the function. | A failing pytest test showed the second call contained the first call's line. |
| 6 | `invoice_total` | The first invoice line was omitted from the subtotal. | The loop started at index 1 with `range(1, len(lines))`. | Start the loop at index 0. | A failing pytest test for two lines returned only the second line's amount. |

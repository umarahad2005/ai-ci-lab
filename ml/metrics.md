# Model Metrics

| Features | Model | Precision | Recall | False alarm rate |
|---|---|---|---|---|
| before | Logistic regression | 0.679 | 0.585 | 0.212 |
| before | Random forest | 0.541 | 0.508 | 0.329 |
| after | Logistic regression | 0.705 | 0.662 | 0.212 |
| after | Random forest | 0.621 | 0.631 | 0.294 |

I switched the saved model to logistic regression with the new features because it has the best balance of precision and recall (F1 = 0.683).

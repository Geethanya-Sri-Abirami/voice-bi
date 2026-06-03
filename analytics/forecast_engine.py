from sklearn.linear_model import LinearRegression


def forecast_sales(df):

    yearly_sales = (
        df.groupby("Year")["Sales"]
        .sum()
        .reset_index()
    )

    X = yearly_sales[["Year"]]
    y = yearly_sales["Sales"]

    model = LinearRegression()
    model.fit(X, y)

    next_year = int(
        yearly_sales["Year"].max()
    ) + 1

    prediction = model.predict(
        [[next_year]]
    )[0]

    return {
        "year": next_year,
        "prediction": float(prediction),
        "history": yearly_sales
    }
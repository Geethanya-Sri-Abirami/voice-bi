from analytics.forecast_engine import forecast_sales


class QueryEngine:

    def __init__(self, df):
        self.df = df

    # -----------------------------------
    # Helper
    # -----------------------------------

    def get_year_data(self, year):

        if year is None:
            year = int(
                self.df["Year"].max()
            )

        filtered_df = self.df[
            self.df["Year"] == year
        ]

        return filtered_df, year

    # -----------------------------------
    # KPI Queries
    # -----------------------------------

    def total_sales_year(self, year):

        filtered_df, _ = self.get_year_data(year)

        return float(
            filtered_df["Sales"].sum()
        )

    def total_profit_year(self, year):

        filtered_df, _ = self.get_year_data(year)

        return float(
            filtered_df["Profit"].sum()
        )

    # -----------------------------------
    # Trend Analysis
    # -----------------------------------

    def monthly_sales_trend(self, year):

        filtered_df, _ = self.get_year_data(year)

        return (
            filtered_df
            .groupby("Month")["Sales"]
            .sum()
            .reset_index()
        )

    # -----------------------------------
    # Category Analysis
    # -----------------------------------

    def category_sales(self, year):

        filtered_df, _ = self.get_year_data(year)

        return (
            filtered_df
            .groupby("Category")["Sales"]
            .sum()
            .reset_index()
            .sort_values(
                by="Sales",
                ascending=False
            )
        )

    def top_category(self, year):

        filtered_df, _ = self.get_year_data(year)

        result = (
            filtered_df
            .groupby("Category")["Sales"]
            .sum()
            .reset_index()
            .sort_values(
                by="Sales",
                ascending=False
            )
        )

        return result.head(1)

    # -----------------------------------
    # Region Analysis
    # -----------------------------------

    def region_sales(self, year):

        filtered_df, _ = self.get_year_data(year)

        return (
            filtered_df
            .groupby("Region")["Sales"]
            .sum()
            .reset_index()
            .sort_values(
                by="Sales",
                ascending=False
            )
        )

    # -----------------------------------
    # Top Products
    # -----------------------------------

    def top_products(self, year):

        filtered_df, _ = self.get_year_data(year)

        return (
            filtered_df
            .groupby("Product Name")["Sales"]
            .sum()
            .reset_index()
            .sort_values(
                by="Sales",
                ascending=False
            )
            .head(10)
        )

    # -----------------------------------
    # Summary
    # -----------------------------------

    def yearly_summary(self, year):

        filtered_df, year = self.get_year_data(year)

        if filtered_df.empty:

            return {
                "error": f"No data found for {year}"
            }

        sales = float(
            filtered_df["Sales"].sum()
        )

        profit = float(
            filtered_df["Profit"].sum()
        )

        top_category = (
            filtered_df
            .groupby("Category")["Sales"]
            .sum()
            .idxmax()
        )

        return {
            "year": year,
            "sales": sales,
            "profit": profit,
            "top_category": top_category
        }

    # -----------------------------------
    # Recommendation
    # -----------------------------------

    def recommendation_data(self, year):

        filtered_df, year = self.get_year_data(year)

        if filtered_df.empty:

            return {
                "error": f"No data found for {year}"
            }

        sales = float(
            filtered_df["Sales"].sum()
        )

        profit = float(
            filtered_df["Profit"].sum()
        )

        top_category = (
            filtered_df
            .groupby("Category")["Sales"]
            .sum()
            .idxmax()
        )

        top_region = (
            filtered_df
            .groupby("Region")["Sales"]
            .sum()
            .idxmax()
        )

        return {
            "year": year,
            "sales": sales,
            "profit": profit,
            "top_category": top_category,
            "top_region": top_region
        }

    # -----------------------------------
    # Report
    # -----------------------------------

    def report_data(self, year):

        filtered_df, year = self.get_year_data(year)

        if filtered_df.empty:

            return {
                "error": f"No data found for {year}"
            }

        sales = float(
            filtered_df["Sales"].sum()
        )

        profit = float(
            filtered_df["Profit"].sum()
        )

        top_category = (
            filtered_df
            .groupby("Category")["Sales"]
            .sum()
            .idxmax()
        )

        top_region = (
            filtered_df
            .groupby("Region")["Sales"]
            .sum()
            .idxmax()
        )

        top_products = (
            filtered_df
            .groupby("Product Name")["Sales"]
            .sum()
            .sort_values(
                ascending=False
            )
            .head(5)
            .to_dict()
        )

        return {
            "year": year,
            "sales": sales,
            "profit": profit,
            "top_category": top_category,
            "top_region": top_region,
            "top_products": top_products
        }

    # -----------------------------------
    # Main Execution Engine
    # -----------------------------------

    def execute(self, query):

        metric = query.get("metric")
        year = query.get("year")
        operation = query.get("operation")
        dimension = query.get("dimension")

        if operation == "sum":

            if metric == "sales":
                return self.total_sales_year(year)

            elif metric == "profit":
                return self.total_profit_year(year)

        elif operation == "trend":

            return self.monthly_sales_trend(year)

        elif operation == "highest":

            return self.top_category(year)

        elif operation == "summary":

            return self.yearly_summary(year)

        elif operation == "distribution":

            if dimension == "category":
                return self.category_sales(year)

            elif dimension == "region":
                return self.region_sales(year)

        elif operation == "top_products":

            return self.top_products(year)

        elif operation == "recommendation":

            return self.recommendation_data(year)

        elif operation == "report":

            return self.report_data(year)

        elif operation == "forecast":

            return forecast_sales(
                self.df
            )

        return "Unsupported query"
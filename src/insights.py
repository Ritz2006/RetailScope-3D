
import pandas as pd


def generate_business_insights(data):

    insights = []

    if data.empty:
        return insights

    def add_insight(section, finding, evidence, recommendation):
        insights.append({
            "Section": section,
            "Finding": finding,
            "Evidence": evidence,
            "Recommendation": recommendation
        })

    # 1. Category performance
    if {"Category", "Sales", "Profit"}.issubset(data.columns):

        category = data.groupby("Category").agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )

        if not category.empty:
            best = category["Sales"].idxmax()
            worst = category["Profit"].idxmin()

            add_insight(
                "Category Performance",
                f"{best} generates the highest sales.",
                f"Total sales: {category.loc[best, 'Sales']:,.2f}",
                "Study its performance and evaluate opportunities to grow other categories."
            )

            add_insight(
                "Category Performance",
                f"{worst} has the lowest total profit.",
                f"Total profit: {category.loc[worst, 'Profit']:,.2f}",
                "Investigate pricing, discounts and product costs."
            )

    # 2. Regional performance
    if {"Region", "Profit", "Sales"}.issubset(data.columns):

        region = data.groupby("Region").agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum")
        )

        if not region.empty:
            best = region["Profit"].idxmax()

            add_insight(
                "Regional Performance",
                f"{best} generates the highest total profit.",
                f"Total profit: {region.loc[best, 'Profit']:,.2f}",
                "Study this region's performance for practices that may work elsewhere."
            )

    # 3. Monthly sales performance
    if {"OrderDate", "Sales"}.issubset(data.columns):

        dates = data.dropna(subset=["OrderDate"]).copy()
        dates["OrderDate"] = pd.to_datetime(
            dates["OrderDate"], errors="coerce"
        )
        dates = dates.dropna(subset=["OrderDate"])

        if not dates.empty:
            dates["YearMonth"] = dates["OrderDate"].dt.to_period("M")

            monthly = dates.groupby("YearMonth")["Sales"].sum()

            best_month = monthly.idxmax()

            add_insight(
                "Sales Trends",
                f"{best_month} recorded the highest sales.",
                f"Total sales: {monthly.max():,.2f}",
                "Investigate seasonal patterns and the factors behind this performance."
            )

    # 4. Product performance
    if {"SubCategory", "Sales"}.issubset(data.columns):

        products = data.groupby("SubCategory")["Sales"].sum()

        if not products.empty:
            best_product = products.idxmax()

            add_insight(
                "Product Performance",
                f"{best_product} is the highest-selling subcategory.",
                f"Total sales: {products.max():,.2f}",
                "Monitor inventory and evaluate opportunities to grow this segment."
            )

    # 5. Customer behaviour
    customer_columns = {"CustomerName", "OrderID", "Sales"}

    if customer_columns.issubset(data.columns):

        customers = data.groupby("CustomerName").agg(
            Spending=("Sales", "sum"),
            Orders=("OrderID", "nunique")
        )

        if not customers.empty:
            top_customer = customers["Spending"].idxmax()

            add_insight(
                "Customer Behaviour",
                f"{top_customer} is the highest-spending customer.",
                f"Total spending: {customers.loc[top_customer, 'Spending']:,.2f}",
                "Study purchasing patterns and consider suitable retention strategies."
            )

            repeat_count = (customers["Orders"] > 1).sum()
            repeat_percentage = (
                repeat_count / len(customers) * 100
            )

            add_insight(
                "Customer Retention",
                f"{repeat_percentage:.2f}% of customers placed multiple unique orders.",
                f"{repeat_count} out of {len(customers)} customers.",
                "Explore loyalty initiatives and monitor repeat purchases."
            )

    # 6. Customer satisfaction
    if {"Category", "CustomerRating"}.issubset(data.columns):

        ratings = data.groupby("Category")["CustomerRating"].mean().dropna()

        if not ratings.empty:
            lowest = ratings.idxmin()

            add_insight(
                "Customer Satisfaction",
                f"{lowest} has the lowest average customer rating.",
                f"Average rating: {ratings.min():.2f}/5",
                "Investigate customer feedback and satisfaction in this category."
            )

    return insights

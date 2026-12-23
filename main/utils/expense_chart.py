import matplotlib.pyplot as plt
from io import BytesIO


def create_expense_chart(expenses):
    categories = []
    amounts = []

    for category, total in expenses:
        categories.append(category)
        amounts.append(float(total))

    plt.figure(figsize=(8, 5))

    plt.bar(categories, amounts)

    plt.title("Monthly Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount")

    plt.xticks(rotation=45)
    plt.tight_layout()

    image = BytesIO()

    plt.savefig(image, format="png")
    plt.close()

    image.seek(0)

    return image
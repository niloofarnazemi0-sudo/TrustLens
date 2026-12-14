import pandas as pd

def load_data(file_path):
    data = pd.read_csv(file_path)

    print("Data loaded successfully!")
    print("\nCustomer responses:")
    print(data)

    print("\nNumber of responses:", len(data))

    return data


def check_missing_values(data):
    print("\nMissing values:")
    print(data.isnull().sum())


if __name__ == "__main__":
    data = load_data("data/sample_data.csv")
    check_missing_values(data)
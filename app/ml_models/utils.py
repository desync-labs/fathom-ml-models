from sklearn.preprocessing import StandardScaler

def scale(X):
    # Initialize the StandardScaler
    scaler = StandardScaler()

    # Fit the scaler on the data
    X_scaled = scaler.fit_transform(X)

    return scaler, X_scaled
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import GridSearchCV

def train_classifier(X_train, y_train, X_val, y_val):
    model = LinearDiscriminantAnalysis()

    model.fit(X_train, y_train)

    return model
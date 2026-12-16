import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline

from models.log_reg_window import window_model



class StubPipeline:
    def predict(self, X):
        return np.zeros((len(X),), dtype=int)

    def predict_proba(self, X):
        return np.tile(np.array([[0.5, 0.3, 0.2]]), (len(X), 1))


class TestWindowModel:
    def test_stores_window_size_and_delegates(self):
        X = np.array([[0, 1, 2, 1], [1, 1, 0, 2]])
        model = window_model.WindowModel(2, StubPipeline())
        assert model.window_size == 2
        assert np.array_equal(model.predict(X), np.zeros((2,), dtype=int))
        proba = model.predict_proba(X)
        assert proba.shape == (2, 3)
        assert proba[0].tolist() == [0.5, 0.3, 0.2]

    def test_with_real_sklearn_pipeline(self):
        X = np.array([[0, 1], [2, 0], [1, 1], [0, 2], [2, 2]])
        y = np.array([0, 1, 2, 0, 1])
        pipe = Pipeline([("clf", DummyClassifier(strategy="most_frequent"))]).fit(X, y)
        model = window_model.WindowModel(1, pipe)
        assert model.predict(X).shape == (5,)
        assert model.predict_proba(X).shape == (5, 3)

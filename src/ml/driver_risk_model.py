import joblib
import pandas as pd


class DriverRiskModel:

    def __init__(
        self,
        model_path="src/ml/models/driver_risk_model.pkl"
    ):

        self.model = joblib.load(
            model_path
        )

    # =======================================

    def predict(self, result):
        prediction, scores = self.predict_scores(result)
        return prediction, scores[prediction]

    def predict_scores(self, result):

        features = pd.DataFrame([{

            "ear": result.ear,

            "mar": result.mar,

            "pitch": result.pitch,

            "yaw": result.yaw,

            "roll": result.roll,

            "blink_count": result.blink_count,

            "yawn_count": result.yawn_count

        }])

        probabilities = self.model.predict_proba(
            features
        )[0]

        # RandomForestClassifier.predict selects the first maximum of predict_proba.
        prediction = self.model.classes_[probabilities.argmax()]
        return prediction, dict(zip(self.model.classes_, probabilities))
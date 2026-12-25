import unittest
from collections import Counter
from heart_model import _metrics, _stratified_split, build_processed_dataset, load_or_train_model
from server import app

class RealDataPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = build_processed_dataset()
        cls.model, cls.metrics = load_or_train_model()
        cls.client = app.test_client()

    def test_dataset_and_held_out_evaluation(self):
        self.assertEqual(dict(Counter(row['source_file'] for row in self.rows)), self.metrics['source_counts'])
        self.assertEqual(len(self.rows), self.metrics['dataset_size'])
        train, test = _stratified_split(self.rows)
        self.assertEqual((len(train), len(test)), (self.metrics['train_size'], self.metrics['test_size']))
        scores = _metrics(test, self.model)
        self.assertEqual(scores['confusion_matrix'], self.metrics['confusion_matrix'])
        self.assertEqual(round(scores['accuracy'] * 100, 2), self.metrics['test_accuracy'])
        self.assertEqual(round(scores['roc_auc'] * 100, 2), self.metrics['roc_auc'])

    def test_metrics_endpoint_only_returns_measured_values(self):
        response = self.client.get('/metrics')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['model_ready'])
        self.assertEqual(data['dataset_size'], len(self.rows))
        for field in ('clients', 'privacy', 'round'):
            self.assertNotIn(field, data)

    def test_prediction_validates_complete_input(self):
        endpoint = '/predict/heart-disease'
        self.assertEqual(self.client.post(endpoint, json={}).status_code, 400)
        valid = {'age': 55, 'sex': 1, 'cp': 4, 'trestbps': 130, 'chol': 220,
                 'fbs': 0, 'restecg': 0, 'thalach': 150, 'exang': 0,
                 'oldpeak': 1.0, 'slope': 2, 'ca': 0, 'thal': 3}
        result = self.client.post(endpoint, json=valid)
        self.assertEqual(result.status_code, 200)
        self.assertGreaterEqual(result.json['model_score'], 0)
        self.assertLessEqual(result.json['model_score'], 100)
        self.assertNotIn('risk_level', result.json)
        for field, invalid in [('age', -1), ('sex', 9), ('chol', 'nan'), ('ca', 1.5)]:
            self.assertEqual(self.client.post(endpoint, json={**valid, field: invalid}).status_code, 400, field)

if __name__ == '__main__':
    unittest.main()

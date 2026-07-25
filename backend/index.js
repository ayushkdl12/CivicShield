const admin = require('firebase-admin');
const express = require('express');
const cors = require('cors');

const app = express();
app.use(cors());
app.use(express.json({ limit: '10mb' }));

if (!admin.apps.length) {
  admin.initializeApp({
    projectId: process.env.FIREBASE_PROJECT_ID || 'alert360-ef4df'
  });
}

const db = admin.firestore();

app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', service: 'Alert360 Backend', timestamp: new Date() });
});

app.post('/api/alerts/trigger', async (req, res) => {
  try {
    const { userId, userName, location, alertType } = req.body;

    if (!location || typeof location !== 'string') {
      return res.status(400).json({ success: false, error: 'Location is required' });
    }

    const newAlert = {
      userId: userId || 'anonymous',
      userName: userName || 'Civilian Emergency',
      location,
      alertType: alertType || 'SOS',
      status: 'CRITICAL',
      timestamp: admin.firestore.FieldValue.serverTimestamp()
    };

    const docRef = await db.collection('alerts').add(newAlert);
    res.status(201).json({ success: true, alertId: docRef.id });
  } catch (error) {
    console.error('Alert trigger error:', error);
    res.status(500).json({ success: false, error: 'Internal server error' });
  }
});

app.post('/api/dispatch/assign', async (req, res) => {
  try {
    const { alertId, unitId } = req.body;

    if (!alertId || !unitId) {
      return res.status(400).json({ success: false, error: 'alertId and unitId are required' });
    }

    const alertDoc = await db.collection('alerts').doc(alertId).get();
    if (!alertDoc.exists) {
      return res.status(404).json({ success: false, error: 'Alert not found' });
    }

    await db.collection('alerts').doc(alertId).update({
      assignedUnit: unitId,
      status: 'DISPATCHED'
    });

    res.json({ success: true, message: `Unit ${unitId} dispatched to alert ${alertId}` });
  } catch (error) {
    console.error('Dispatch assign error:', error);
    res.status(500).json({ success: false, error: 'Internal server error' });
  }
});

app.use((err, req, res, next) => {
  console.error('Unhandled error:', err);
  res.status(500).json({ success: false, error: 'Internal server error' });
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  console.log(`Alert360 Backend running on port ${PORT}`);
});

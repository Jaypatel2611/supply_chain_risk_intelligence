const express = require('express');
const router = express.Router();
const { exportCsv, exportPdf } = require('../controllers/exportController');

router.get('/export/csv', exportCsv);
router.get('/export/pdf', exportPdf);
router.get('/reports/export', exportCsv); // Fallback mapping if frontend calls reports/export

module.exports = router;
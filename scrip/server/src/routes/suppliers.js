const express = require('express');
const router = express.Router();
const supplierController = require('../controllers/supplierController');
const authMiddleware = require('../middleware/authMiddleware');

// Protect all supplier routes with JWT middleware
router.use(authMiddleware);

router.get('/', supplierController.getSuppliers);
router.get('/:id', supplierController.getSupplierById);
router.get('/:id/risk', supplierController.getSupplierRisk);
router.get('/:id/alternatives', supplierController.getSupplierAlternatives);

module.exports = router;
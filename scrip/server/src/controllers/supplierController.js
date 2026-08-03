const Supplier = require('../models/Supplier');
const RiskScore = require('../models/RiskScore'); // Ensure this matches your RiskScore model filename

// GET /api/v1/suppliers
exports.getSuppliers = async (req, res) => {
  try {
    const suppliers = await Supplier.find();
    res.status(200).json({ success: true, data: suppliers });
  } catch (error) {
    res.status(500).json({ success: false, error: 'Server Error' });
  }
};

// GET /api/v1/suppliers/:id
exports.getSupplierById = async (req, res) => {
  try {
    const supplier = await Supplier.findById(req.params.id);
    if (!supplier) {
      return res.status(404).json({ success: false, error: 'Supplier not found' });
    }
    res.status(200).json({ success: true, data: supplier });
  } catch (error) {
    res.status(400).json({ success: false, error: 'Invalid ID format' });
  }
};

// GET /api/v1/suppliers/:id/risk
exports.getSupplierRisk = async (req, res) => {
  try {
    const risks = await RiskScore.find({ supplier_id: req.params.id });
    res.status(200).json({ success: true, data: risks });
  } catch (error) {
    res.status(400).json({ success: false, error: 'Invalid ID format' });
  }
};

// GET /api/v1/suppliers/:id/alternatives
exports.getSupplierAlternatives = async (req, res) => {
  try {
    const originalSupplier = await Supplier.findById(req.params.id);
    if (!originalSupplier) {
      return res.status(404).json({ success: false, error: 'Supplier not found' });
    }

    // Finds up to 3 suppliers in the same category but a different region
    const alternatives = await Supplier.find({
      category: originalSupplier.category,
      _id: { $ne: originalSupplier._id },
      region: { $ne: originalSupplier.region }
    }).limit(3);

    res.status(200).json({ success: true, data: alternatives });
  } catch (error) {
    res.status(400).json({ success: false, error: 'Invalid ID format' });
  }
};
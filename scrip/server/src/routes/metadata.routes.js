
const express = require('express');
const router = express.Router();
const { getDatasets, getModels } = require('../controllers/metadataController');

router.get('/datasets', getDatasets);
router.get('/models', getModels);

module.exports = router;
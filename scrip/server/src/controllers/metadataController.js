// Example paths - adjust to match your actual model files or metadata storage
// If you store metadata in specific models, import them here:
// const DatasetModel = require('../models/Dataset.model'); 
// const ModelRegistry = require('../models/ModelRegistry.model');

// 1. Get Datasets Metadata (/api/v1/datasets)
const getDatasets = async (req, res) => {
    try {
        // Fetch your dataset metadata from your DB or storage record
        // const datasets = await DatasetModel.find().sort({ createdAt: -1 });
        
        // Placeholder/Mock structure if querying file-based registry or collection:
        const datasets = [
            { id: 'train_data.json', version: 'v1', records: 400, status: 'ready', updatedAt: new Date().toISOString() },
            { id: 'test_data.json', version: 'v1', records: 100, status: 'ready', updatedAt: new Date().toISOString() }
        ];

        return res.status(200).json({
            success: true,
            data: datasets,
            timestamp: new Date().toISOString()
        });
    } catch (error) {
        console.error('Error fetching datasets metadata:', error);
        return res.status(500).json({ success: false, error: 'Server error fetching datasets' });
    }
};

// 2. Get Models Metadata (/api/v1/models)
const getModels = async (req, res) => {
    try {
        // Fetch your model registry records from your DB
        // const models = await ModelRegistry.find().sort({ createdAt: -1 });

        const models = [
            { name: 'DistilBERT-relevance', version: '1.0.0', framework: 'PyTorch', status: 'active', updatedAt: new Date().toISOString() }
        ];

        return res.status(200).json({
            success: true,
            data: models,
            timestamp: new Date().toISOString()
        });
    } catch (error) {
        console.error('Error fetching models metadata:', error);
        return res.status(500).json({ success: false, error: 'Server error fetching models' });
    }
};

module.exports = { getDatasets, getModels };
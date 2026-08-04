const Event = require('../models/Event');
const createCsvWriter = require('csv-writer').createObjectCsvStringifier;
const PDFDocument = require('pdfkit');

// 1. Export CSV (/api/v1/export/csv or /api/v1/reports/export)
const exportCsv = async (req, res) => {
    try {
        const events = await Event.find().sort({ createdAt: -1 }).limit(100);

        const csvStringifier = createCsvWriter({
            header: [
                { id: 'title', title: 'Title' },
                { id: 'riskType', title: 'Risk Type' },
                { id: 'severity', title: 'Severity' },
                { id: 'createdAt', title: 'Date' }
            ]
        });

        const records = events.map(e => ({
            title: e.title || 'N/A',
            riskType: e.riskType || 'N/A',
            severity: e.severity || 0,
            createdAt: e.createdAt ? e.createdAt.toISOString() : 'N/A'
        }));

        const htmlOrCsvData = csvStringifier.getHeaderString() + csvStringifier.stringifyRecords(records);

        res.setHeader('Content-Type', 'text/csv');
        res.setHeader('Content-Disposition', 'attachment; filename=scrip_reports.csv');
        return res.status(200).send(htmlOrCsvData);
    } catch (error) {
        console.error('CSV export error:', error);
        return res.status(500).json({ success: false, error: 'Failed to generate CSV export' });
    }
};

// 2. Export PDF (/api/v1/export/pdf)
const exportPdf = async (req, res) => {
    try {
        const events = await Event.find().sort({ createdAt: -1 }).limit(20);

        res.setHeader('Content-Type', 'application/pdf');
        res.setHeader('Content-Disposition', 'attachment; filename=scrip_reports.pdf');

        const doc = new PDFDocument();
        doc.pipe(res);

        doc.fontSize(20).text('SCRIP - Risk Events Report', { align: 'center' });
        doc.moveDown();

        events.forEach((e, index) => {
            doc.fontSize(12).text(`${index + 1}. ${e.title || 'Untitled'} (Risk: ${e.riskType}, Severity: ${e.severity})`);
        });

        doc.end();
    } catch (error) {
        console.error('PDF export error:', error);
        return res.status(500).json({ success: false, error: 'Failed to generate PDF export' });
    }
};

module.exports = { exportCsv, exportPdf };
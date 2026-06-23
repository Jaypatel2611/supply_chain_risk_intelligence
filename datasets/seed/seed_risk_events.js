/**
 * Seed script: inserts sample risk events into MongoDB.
 *
 * Usage:
 *   cd scrip/server
 *   node ../datasets/seed/seed_risk_events.js
 */

require('dotenv').config({ path: require('path').join(__dirname, '../../server/.env') });
const mongoose = require('mongoose');

const SAMPLE_EVENTS = [
  {
    title: 'Surat GIDC Flood Alert — Textile Zone',
    description: 'Severe flooding in the GIDC industrial estate threatens textile and chemical manufacturers. River Tapi has breached warning levels.',
    riskType: 'natural_disaster',
    riskSubType: 'flood',
    severity: 'high',
    severityScore: 78,
    status: 'active',
    location: { city: 'Surat', state: 'Gujarat', country: 'IN', coordinates: { type: 'Point', coordinates: [72.8311, 21.1702] } },
    affectedIndustries: ['textile', 'chemical'],
    affectedCommodities: ['cotton fabric', 'yarn'],
    estimatedDurationDays: 5,
  },
  {
    title: 'Pune Auto Components — Labor Strike',
    description: 'Indefinite strike by 8,000 workers at the Pune automotive cluster. Production of engine components and brake systems halted.',
    riskType: 'labor',
    riskSubType: 'strike',
    severity: 'high',
    severityScore: 70,
    status: 'active',
    location: { city: 'Pune', state: 'Maharashtra', country: 'IN', coordinates: { type: 'Point', coordinates: [73.8567, 18.5204] } },
    affectedIndustries: ['automotive'],
    affectedCommodities: ['brake components', 'engine parts'],
    estimatedDurationDays: 10,
  },
  {
    title: 'JNPT Mumbai Port Congestion',
    description: 'Container dwell time at JNPT has reached 12 days due to vessel congestion. All import/export sectors affected.',
    riskType: 'logistics',
    riskSubType: 'port_congestion',
    severity: 'medium',
    severityScore: 60,
    status: 'active',
    location: { city: 'Mumbai', state: 'Maharashtra', country: 'IN', coordinates: { type: 'Point', coordinates: [72.8777, 19.0760] } },
    affectedIndustries: ['textile', 'electronics', 'packaging'],
    affectedCommodities: ['electronic component', 'cotton fabric'],
    estimatedDurationDays: 14,
  },
  {
    title: 'US Pharma Tariff — India API Exports',
    description: 'New US tariffs of 25% imposed on Indian API exports. Expected to impact Indian pharma revenue by ~$2B annually.',
    riskType: 'regulatory',
    riskSubType: 'sanctions',
    severity: 'critical',
    severityScore: 88,
    status: 'active',
    location: { city: '', state: '', country: 'IN', coordinates: { type: 'Point', coordinates: [78.9629, 20.5937] } },
    affectedIndustries: ['pharmaceutical'],
    affectedCommodities: ['pharmaceutical', 'API'],
    estimatedDurationDays: 180,
  },
  {
    title: 'Gujarat Earthquake — Industrial Corridor Impact',
    description: 'Earthquake has caused structural damage to warehouses in the Kutch-Bhuj industrial corridor. Assessment ongoing.',
    riskType: 'natural_disaster',
    riskSubType: 'earthquake',
    severity: 'critical',
    severityScore: 85,
    status: 'monitoring',
    location: { city: 'Bhuj', state: 'Gujarat', country: 'IN', coordinates: { type: 'Point', coordinates: [69.6693, 23.2420] } },
    affectedIndustries: ['textile', 'steel'],
    affectedCommodities: ['cotton fabric', 'steel coils'],
    estimatedDurationDays: 30,
  },
];

async function seedRiskEvents() {
  await mongoose.connect(process.env.MONGODB_URI, { dbName: 'scrip_db' });
  console.log('✅ Connected to MongoDB');

  const RiskEvent = require('../../server/src/models/RiskEvent.model');
  const Organization = require('../../server/src/models/Organization.model');
  const Supplier = require('../../server/src/models/Supplier.model');

  const org = await Organization.findOne();
  if (!org) {
    console.error('No organization found. Run seed_suppliers.js first.');
    process.exit(1);
  }

  // Get a few suppliers to attach as affected
  const suppliers = await Supplier.find({ organizationId: org._id }).limit(10).lean();

  // Clear existing events
  await RiskEvent.deleteMany({});

  for (const eventData of SAMPLE_EVENTS) {
    // Attach 2-4 random suppliers as affected
    const affected = suppliers
      .slice(0, Math.floor(Math.random() * 3) + 2)
      .map((s) => ({
        supplierId: s._id,
        organizationId: org._id,
        relevanceScore: +(0.4 + Math.random() * 0.5).toFixed(2),
        alertGenerated: false,
      }));

    await RiskEvent.create({ ...eventData, affectedSuppliers: affected });
  }

  console.log(`✅ Inserted ${SAMPLE_EVENTS.length} risk events`);
  await mongoose.disconnect();
}

seedRiskEvents().catch((err) => {
  console.error('Seed failed:', err.message);
  process.exit(1);
});

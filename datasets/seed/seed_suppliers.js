/**
 * Seed script: inserts 50 synthetic Indian suppliers into MongoDB.
 *
 * Usage:
 *   cd scrip/server
 *   node ../datasets/seed/seed_suppliers.js
 *
 * Requires server/.env to be configured (reads MONGODB_URI).
 */

require('dotenv').config({ path: require('path').join(__dirname, '../../server/.env') });
const mongoose = require('mongoose');

// ── Synthetic data pools ───────────────────────────────────────────────────────

const CITIES = [
  { city: 'Surat', state: 'Gujarat', coords: [72.8311, 21.1702] },
  { city: 'Mumbai', state: 'Maharashtra', coords: [72.8777, 19.0760] },
  { city: 'Pune', state: 'Maharashtra', coords: [73.8567, 18.5204] },
  { city: 'Ahmedabad', state: 'Gujarat', coords: [72.5714, 23.0225] },
  { city: 'Chennai', state: 'Tamil Nadu', coords: [80.2707, 13.0827] },
  { city: 'Bengaluru', state: 'Karnataka', coords: [77.5946, 12.9716] },
  { city: 'Hyderabad', state: 'Telangana', coords: [78.4867, 17.3850] },
  { city: 'Coimbatore', state: 'Tamil Nadu', coords: [76.9558, 11.0168] },
  { city: 'Ludhiana', state: 'Punjab', coords: [75.8573, 30.9010] },
  { city: 'Kanpur', state: 'Uttar Pradesh', coords: [80.3461, 26.4499] },
  { city: 'Nashik', state: 'Maharashtra', coords: [73.7898, 19.9975] },
  { city: 'Jamshedpur', state: 'Jharkhand', coords: [86.1846, 22.8046] },
  { city: 'Rajkot', state: 'Gujarat', coords: [70.8022, 22.3039] },
  { city: 'Vadodara', state: 'Gujarat', coords: [73.1812, 22.3072] },
  { city: 'Noida', state: 'Uttar Pradesh', coords: [77.3910, 28.5355] },
];

const CATEGORIES = [
  'Textile', 'Electronics', 'Packaging', 'Chemicals',
  'Automotive', 'Pharmaceutical', 'Steel & Metal', 'Plastics & Rubber',
];

const CATEGORY_COMMODITIES = {
  'Textile': ['cotton fabric', 'woven labels', 'yarn', 'dyed fabric'],
  'Electronics': ['PCB assembly', 'semiconductors', 'connectors', 'capacitors'],
  'Packaging': ['corrugated boxes', 'plastic containers', 'labels', 'shrink wrap'],
  'Chemicals': ['industrial solvent', 'adhesive', 'coating material', 'polymer'],
  'Automotive': ['brake components', 'engine parts', 'fasteners', 'rubber seals'],
  'Pharmaceutical': ['API', 'excipients', 'packaging foil', 'glass vials'],
  'Steel & Metal': ['steel coils', 'alloy bars', 'forged parts', 'castings'],
  'Plastics & Rubber': ['PVC granules', 'rubber sheets', 'moulded parts', 'gaskets'],
};

const CERTIFICATIONS = ['ISO9001', 'ISO14001', 'IATF16949', 'GMP', 'FSSC22000', 'SA8000'];

const COMPANY_SUFFIXES = ['Pvt Ltd', 'Industries', 'Manufacturing Co', 'Enterprises', 'Works'];

const FIRST_WORDS = [
  'Surat', 'Mumbai', 'Gujarat', 'Bharat', 'India', 'National', 'Premier',
  'Apex', 'Global', 'Star', 'Super', 'Modern', 'Advanced', 'United', 'Allied',
];

function rand(arr) { return arr[Math.floor(Math.random() * arr.length)]; }
function randFloat(min, max) { return +(Math.random() * (max - min) + min).toFixed(3); }
function randInt(min, max) { return Math.floor(Math.random() * (max - min + 1)) + min; }

function generateSupplierName(category) {
  return `${rand(FIRST_WORDS)} ${category.split(' ')[0]} ${rand(COMPANY_SUFFIXES)}`;
}

async function seedSuppliers() {
  await mongoose.connect(process.env.MONGODB_URI, { dbName: 'scrip_db' });
  console.log('✅ Connected to MongoDB');

  const Supplier = require('../../server/src/models/Supplier.model');

  // Find any existing organization to associate suppliers with
  const Organization = require('../../server/src/models/Organization.model');
  let org = await Organization.findOne();
  if (!org) {
    org = await Organization.create({
      name: 'Demo Manufacturing Co',
      industry: 'automotive',
      country: 'IN',
    });
    console.log(`Created demo organization: ${org.name}`);
  }

  const suppliers = [];
  for (let i = 0; i < 50; i++) {
    const location = rand(CITIES);
    const category = rand(CATEGORIES);
    const tier = randInt(1, 3);
    const score = randFloat(15, 92);
    const prevScore = Math.max(0, score + randFloat(-15, 15));
    const trend = score > prevScore + 2 ? 'increasing' : score < prevScore - 2 ? 'decreasing' : 'stable';

    suppliers.push({
      organizationId: org._id,
      name: generateSupplierName(category),
      tier,
      category,
      commodities: CATEGORY_COMMODITIES[category].slice(0, randInt(1, 3)),
      location: {
        city: location.city,
        state: location.state,
        country: 'IN',
        coordinates: { type: 'Point', coordinates: location.coords },
      },
      criticality: rand(['critical', 'high', 'medium', 'low']),
      isSingleSource: Math.random() < 0.2,
      performance: {
        onTimeDeliveryRate: randFloat(0.6, 0.99),
        qualityRejectionRate: randFloat(0.005, 0.08),
        avgLeadTimeDays: randInt(7, 45),
        totalPOs: randInt(10, 200),
      },
      riskScore: {
        current: score,
        previous: prevScore,
        trend,
        components: {
          geographic: randFloat(20, 70),
          performance: randFloat(10, 80),
          news: randFloat(0, 90),
          concentration: Math.random() < 0.2 ? 80 : 30,
        },
        calculatedAt: new Date(Date.now() - randInt(0, 7) * 24 * 60 * 60 * 1000),
      },
      annualSpendINR: randInt(500000, 20000000),
      certifications: Math.random() > 0.5 ? [rand(CERTIFICATIONS)] : [],
      isActive: true,
    });
  }

  // Delete existing seeded suppliers for this org to avoid duplicates on re-run
  const deleted = await Supplier.deleteMany({ organizationId: org._id });
  if (deleted.deletedCount > 0) {
    console.log(`Removed ${deleted.deletedCount} existing suppliers`);
  }

  await Supplier.insertMany(suppliers);
  console.log(`✅ Inserted ${suppliers.length} suppliers for org: ${org.name}`);
  await mongoose.disconnect();
}

seedSuppliers().catch((err) => {
  console.error('Seed failed:', err.message);
  process.exit(1);
});

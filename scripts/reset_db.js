/**
 * Reset the scrip_db database: drop all collections then re-seed.
 * WARNING: Destroys all data. Development use only.
 *
 * Usage:
 *   cd scrip/server
 *   node ../scripts/reset_db.js
 */

require('dotenv').config({ path: require('path').join(__dirname, '../server/.env') });
const mongoose = require('mongoose');
const { execSync } = require('child_process');
const path = require('path');

async function resetDb() {
  if (process.env.NODE_ENV === 'production') {
    console.error('❌ Cannot reset database in production!');
    process.exit(1);
  }

  console.log('⚠️  Connecting to database...');
  await mongoose.connect(process.env.MONGODB_URI, { dbName: 'scrip_db' });

  const collections = await mongoose.connection.db.listCollections().toArray();
  console.log(`Found ${collections.length} collections to drop.`);

  for (const col of collections) {
    await mongoose.connection.db.dropCollection(col.name);
    console.log(`  Dropped: ${col.name}`);
  }

  await mongoose.disconnect();
  console.log('✅ All collections dropped.\n');

  console.log('Re-seeding...');
  const seedDir = path.join(__dirname, '../datasets/seed');

  execSync(`node ${path.join(seedDir, 'seed_suppliers.js')}`, { stdio: 'inherit' });
  execSync(`node ${path.join(seedDir, 'seed_news.js')}`, { stdio: 'inherit' });
  execSync(`node ${path.join(seedDir, 'seed_risk_events.js')}`, { stdio: 'inherit' });

  console.log('\n✅ Database reset and reseeded successfully.');
}

resetDb().catch((err) => {
  console.error('Reset failed:', err.message);
  process.exit(1);
});

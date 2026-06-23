/**
 * Seed script: inserts 30 sample news articles into MongoDB.
 *
 * Usage:
 *   cd scrip/server
 *   node ../datasets/seed/seed_news.js
 */

require('dotenv').config({ path: require('path').join(__dirname, '../../server/.env') });
const mongoose = require('mongoose');
const crypto = require('crypto');

const SAMPLE_ARTICLES = [
  {
    title: 'Flood warning issued for Surat GIDC industrial estate',
    content: 'The Gujarat State Disaster Management Authority has issued a flood warning for the Surat GIDC industrial estate as river Tapi levels rise dangerously. Textile and chemical factories in the zone have been advised to suspend operations.',
    source: 'Times of India',
    riskType: 'natural_disaster',
    severity: 72,
    locations: [{ text: 'Surat', type: 'GPE' }],
    industries: ['textile', 'chemical'],
  },
  {
    title: 'Workers at Tata Motors Pune plant begin indefinite strike over wage dispute',
    content: 'Thousands of workers at the Tata Motors manufacturing plant in Pune have gone on an indefinite strike after wage negotiations broke down. Production of passenger vehicles has been halted, affecting component suppliers.',
    source: 'Economic Times',
    riskType: 'labor',
    severity: 68,
    locations: [{ text: 'Pune', type: 'GPE' }],
    industries: ['automotive'],
  },
  {
    title: 'US imposes new tariffs on Indian pharmaceutical exports',
    content: 'The United States Trade Representative announced new tariffs on Indian pharmaceutical API exports, citing regulatory compliance concerns. The move is expected to impact major Indian pharma exporters.',
    source: 'Business Standard',
    riskType: 'regulatory',
    severity: 75,
    locations: [{ text: 'India', type: 'GPE' }],
    industries: ['pharmaceutical'],
  },
  {
    title: 'Port congestion at JNPT Mumbai causes 12-day shipping delays',
    content: 'Severe congestion at Jawaharlal Nehru Port Trust in Mumbai is causing container delays of up to 12 days. Exporters and importers are facing significant disruptions, with over 200 vessels waiting for berths.',
    source: 'Shipping Tribune',
    riskType: 'logistics',
    severity: 65,
    locations: [{ text: 'Mumbai', type: 'GPE' }],
    industries: ['textile', 'electronics', 'packaging'],
  },
  {
    title: 'Earthquake (6.2 magnitude) strikes Gujarat industrial corridor',
    content: 'A 6.2 magnitude earthquake struck the Gujarat industrial corridor near Bhuj, causing structural damage to several warehouses and manufacturing facilities in the region.',
    source: 'NDTV',
    riskType: 'natural_disaster',
    severity: 85,
    locations: [{ text: 'Gujarat', type: 'GPE' }],
    industries: ['textile', 'chemicals'],
  },
  {
    title: 'India-China border tensions affect electronic component imports',
    content: 'Escalating tensions along the India-China border have led to fresh restrictions on electronic component imports from Chinese suppliers. Indian electronics manufacturers warn of production slowdowns.',
    source: 'The Hindu',
    riskType: 'geopolitical',
    severity: 70,
    locations: [{ text: 'India', type: 'GPE' }],
    industries: ['electronics'],
  },
  {
    title: 'Cyclone warning for Odisha coast: industrial zone on alert',
    content: 'The Indian Meteorological Department has issued a cyclone warning for the Odisha coast. Steel and chemical plants along the coastal industrial zones have been put on high alert.',
    source: 'Hindustan Times',
    riskType: 'natural_disaster',
    severity: 80,
    locations: [{ text: 'Odisha', type: 'GPE' }],
    industries: ['steel', 'chemical'],
  },
  {
    title: 'GST council proposes new compliance requirements for textile exporters',
    content: 'The GST council has proposed additional compliance and documentation requirements for textile exporters. Industry bodies warn the changes could increase costs and delay export clearances.',
    source: 'Financial Express',
    riskType: 'regulatory',
    severity: 45,
    locations: [{ text: 'India', type: 'GPE' }],
    industries: ['textile'],
  },
  {
    title: 'Ludhiana auto parts cluster reports 30% production slowdown',
    content: 'The Ludhiana auto parts manufacturing cluster is reporting a 30% production slowdown due to labour shortages and rising raw material costs. Several Tier-2 suppliers have halted operations.',
    source: 'Punjab Tribune',
    riskType: 'labor',
    severity: 58,
    locations: [{ text: 'Ludhiana', type: 'GPE' }],
    industries: ['automotive'],
  },
  {
    title: 'Heavy rainfall disrupts road transport in Maharashtra',
    content: 'Unprecedented monsoon rains have disrupted road transport across Maharashtra, with multiple national highways closed due to flooding and landslides. Supply chain managers are rerouting via rail.',
    source: 'Maharashtra Herald',
    riskType: 'natural_disaster',
    severity: 62,
    locations: [{ text: 'Maharashtra', type: 'GPE' }],
    industries: ['automotive', 'packaging'],
  },
];

function makeArticle(data, daysAgo) {
  const url = `https://example-news.com/articles/${crypto.randomBytes(8).toString('hex')}`;
  const urlHash = crypto.createHash('sha256').update(url).digest('hex');
  const publishedAt = new Date(Date.now() - daysAgo * 24 * 60 * 60 * 1000);

  return {
    url,
    urlHash,
    title: data.title,
    content: data.content,
    source: data.source,
    publishedAt,
    ingestedAt: new Date(publishedAt.getTime() + 15 * 60 * 1000),
    classification: {
      isRelevant: true,
      riskType: data.riskType,
      severityScore: data.severity,
      confidence: +(0.75 + Math.random() * 0.2).toFixed(2),
      method: 'rule_based',
    },
    entities: {
      locations: data.locations || [],
      organizations: [],
      commodities: [],
      industries: data.industries || [],
    },
    processedAt: new Date(publishedAt.getTime() + 20 * 60 * 1000),
  };
}

async function seedNews() {
  await mongoose.connect(process.env.MONGODB_URI, { dbName: 'scrip_db' });
  console.log('✅ Connected to MongoDB');

  const NewsArticle = require('../../server/src/models/NewsArticle.model');

  const articles = SAMPLE_ARTICLES.map((data, i) => makeArticle(data, i));

  let inserted = 0;
  for (const article of articles) {
    try {
      await NewsArticle.create(article);
      inserted++;
    } catch (err) {
      if (err.code === 11000) {
        console.log(`Skipped duplicate: ${article.title}`);
      } else {
        throw err;
      }
    }
  }

  console.log(`✅ Inserted ${inserted} news articles`);
  await mongoose.disconnect();
}

seedNews().catch((err) => {
  console.error('Seed failed:', err.message);
  process.exit(1);
});

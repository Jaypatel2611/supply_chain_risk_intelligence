const axios = require('axios');
const Event = require('../models/Event');
// Assuming you have a function to fetch raw articles from NewsAPI/EventRegistry
const { fetchRawArticles } = require('../utils/newsFetcher'); 

const ML_API_URL = 'http://localhost:8000/api/v1/models/predict';
const NER_API_URL = 'http://localhost:8000/api/v1/ner'; // Adjust if NER is on a different port

exports.runRiskPipeline = async () => {
  console.log('[Pipeline] Starting end-to-end risk ingestion...');

  try {
    // Step 1: Ingest & Clean
    const articles = await fetchRawArticles(); 
    
    for (const article of articles) {
      const combinedText = `${article.title} ${article.content}`.trim();

      // Step 2: Call ML for Classification
      const mlResponse = await axios.post(ML_API_URL, { text: combinedText });
      const { relevant, risk_type, relevant_confidence, risk_type_confidence } = mlResponse.data.data;

      // If it's not relevant, we can skip heavy processing
      if (relevant === 0) continue;

      // Step 3: Named Entity Recognition (NER)
      const nerResponse = await axios.post(NER_API_URL, { text: combinedText });
      const { locations, organizations } = nerResponse.data;

      // Step 4: Rule-Based Severity Calculation
      let severityScore = calculateSeverity(combinedText);

      // Step 5: Save to MongoDB & Trigger Alerts
      const newEvent = await Event.create({
        title: article.title,
        content: combinedText,
        source_url: article.url,
        classification: {
          relevant,
          risk_type,
          confidence: relevant_confidence,
          severityScore
        },
        entities: {
          locations,
          organizations
        },
        processedAt: new Date()
      });

      console.log(`[Pipeline] Successfully processed and stored event: ${newEvent._id}`);
      
      // Note: The Alert auto-creation Mongoose hook you built yesterday 
      // will automatically fire here if the score is high enough!
    }
    
    console.log('[Pipeline] Execution complete.');
  } catch (error) {
    console.error('[Pipeline] Error during execution:', error.message);
  }
};

// Helper function for Step 4 (Severity)
function calculateSeverity(text) {
  const lowerText = text.toLowerCase();
  if (lowerText.includes('shutdown') || lowerText.includes('closure') || lowerText.includes('major delay')) {
    return 4;
  }
  if (lowerText.includes('strike') || lowerText.includes('blockade')) {
    return 3;
  }
  return 1; // Default low severity
}
const axios = require('axios');
const RawArticle = require('../models/RawArticle'); // Assuming you have a basic schema for this

// Utility to strip HTML tags as requested by the ML team
const stripHtml = (htmlString) => {
  if (!htmlString) return '';
  return htmlString.replace(/<[^>]*>?/gm, '').trim();
};

exports.fetchRawArticles = async () => {
  console.log('[Ingestion] Fetching new articles from NewsAPI/EventRegistry...');
  
  try {
    // Replace with your actual NewsAPI or EventRegistry endpoint and key
    const response = await axios.get('https://newsapi.org/v2/top-headlines?category=business&apiKey=YOUR_API_KEY');
    
    const processedArticles = [];

    for (const article of response.data.articles) {
      if (!article.content) continue;

      // Clean the HTML from the content
      const cleanContent = stripHtml(article.content);
      const cleanTitle = stripHtml(article.title);

      // Save raw article to MongoDB
      const savedRaw = await RawArticle.create({
        title: cleanTitle,
        content: cleanContent,
        url: article.url,
        source: article.source.name,
        publishedAt: article.publishedAt
      });

      processedArticles.push(savedRaw);
    }

    return processedArticles;
  } catch (error) {
    console.error('[Ingestion] Failed to fetch articles:', error.message);
    return [];
  }
};
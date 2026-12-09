function publicationMatches(row, query, topics = []) {
  const normalize = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase();
  if (topics.length) {
    const tags = JSON.parse(row.dataset.topics || '[]').map(normalize);
    return topics.every(topic => tags.includes(normalize(topic)));
  }
  const words = normalize(row.dataset.catalogueKeywords);
  return normalize(query).trim().split(/\s+/).every(term => words.includes(term));
}

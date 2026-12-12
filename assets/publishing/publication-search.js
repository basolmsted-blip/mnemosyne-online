function publicationMatches(row, query, topics = []) {
  const normalize = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase();
  if (topics.length) {
    const tags = JSON.parse(row.dataset.topics || '[]').map(normalize);
    return topics.every(topic => tags.includes(normalize(topic)));
  }
  const tokenize = text => normalize(text).match(/[\p{L}\p{N}]+/gu) || [];
  const words = tokenize(row.dataset.catalogueKeywords);
  return tokenize(query).every(term => words.some(word => word.startsWith(term)));
}

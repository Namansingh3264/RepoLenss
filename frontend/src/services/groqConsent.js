const groqDisclosure = 'This operation can send repository content or your question to Groq. Allow this request?';

function key(userId, repoId) {
  return `repolens:groq-consent:v1:${userId}:${repoId}`;
}

export function hasGroqConsent(userId, repoId) {
  return Boolean(userId && repoId && localStorage.getItem(key(userId, repoId)) === 'allow');
}

export function revokeGroqConsent(userId, repoId) {
  localStorage.removeItem(key(userId, repoId));
}

export function approveExternalRequest(detail, repoId, token) {
  if (!token || token !== localStorage.getItem('codechat_token')) return false;
  const userId = JSON.parse(localStorage.getItem('codechat_user') || 'null')?.id;
  if (!userId || !repoId || detail !== groqDisclosure) return window.confirm(detail);
  if (hasGroqConsent(userId, repoId)) return true;
  if (!window.confirm('Allow this repository’s content and your questions to be sent to Groq? This browser will remember your choice for this repository. Revoke access in Profile & Settings.')) return false;
  localStorage.setItem(key(userId, repoId), 'allow');
  return true;
}

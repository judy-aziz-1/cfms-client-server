// ═══════════════════════════════════════════════════
//  files.js — Shared file utilities
//  Used by dashboard.js and admin.js
// ═══════════════════════════════════════════════════

/**
 * Returns an emoji icon based on file type or name
 */
function fileIconByName(name) {
  if (!name) return '📄';
  const ext = name.split('.').pop().toLowerCase();
  const icons = {
    pdf:  '📕', png: '🖼', jpg: '🖼', jpeg: '🖼',
    gif:  '🖼', svg: '🖼', webp: '🖼',
    zip:  '🗜', rar: '🗜', '7z': '🗜',
    doc:  '📝', docx: '📝', txt: '📝', md: '📝',
    js:   '💻', py: '💻', json: '💻', ts: '💻',
    css:  '💻', html: '💻', sql: '💻',
    ppt:  '📊', pptx: '📊',
    xls:  '📊', xlsx: '📊',
    mp4:  '🎬', avi: '🎬', mov: '🎬',
    mp3:  '🎵', wav: '🎵',
    folder: '📁'
  };
  return icons[ext] || '📄';
}

/**
 * Formats bytes into human-readable size string
 */
function formatSize(bytes) {
  if (!bytes || bytes === 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${units[i]}`;
}

/**
 * Formats an ISO date string into a readable date
 */
function formatDate(dateStr) {
  if (!dateStr) return '—';
  return new Date(dateStr).toLocaleDateString('en-GB', {
    year: 'numeric', month: 'short', day: 'numeric',
    hour: '2-digit', minute: '2-digit'
  });
}

/**
 * Escapes HTML special characters to prevent XSS
 */
function escHtml(str) {
  if (!str) return '';
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}
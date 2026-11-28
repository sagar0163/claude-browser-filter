// Run in the Browser pane on a YouTube page. Skips or fast-forwards video ads.
// Lasts until the page is reloaded. May break when YouTube changes its page.
(() => {
  if (!/(^|\.)youtube\.com$/.test(location.hostname)) return 'not a YouTube page';
  if (window.__claudeAdSkipper) return 'already running';
  const state = { skipped: 0 };
  let mutedBefore = null; // the user's mute setting, saved while an ad plays
  let lastAd = '';
  window.__claudeAdSkipper = state;
  setInterval(() => {
    const player = document.querySelector('#movie_player');
    const video = player?.querySelector('video');
    if (!video) return;
    if (!player.classList.contains('ad-showing')) {
      if (mutedBefore !== null) {
        video.muted = mutedBefore;
        mutedBefore = null;
      }
      lastAd = '';
      return;
    }
    if (mutedBefore === null) mutedBefore = video.muted;
    video.muted = true;
    if (Number.isFinite(video.duration) && video.duration > 0) {
      if (video.currentSrc + video.duration !== lastAd) {
        lastAd = video.currentSrc + video.duration;
        state.skipped++;
      }
      video.currentTime = video.duration;
    }
    player.querySelector('.ytp-skip-ad-button, .ytp-ad-skip-button, .ytp-ad-skip-button-modern')?.click();
  }, 300);
  return 'started';
})();

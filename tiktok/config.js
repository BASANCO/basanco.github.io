/* Basan Co TikTok tool settings. Both values are safe to publish: the client key is public in every
   TikTok sign-in link, and the client secret lives only in the Apps Script helper's Script Properties. */
window.BASANCO_TIKTOK = {
  clientKey: "sbawny7053xbb6r82s",   // TikTok client key (the Sandbox key while testing, the production key after approval)
  helperUrl: "https://script.google.com/macros/s/AKfycbw_6vO15fDypmEHUF9tzb_PpNwqEoDwzPHO9vlVJ98doO6C2hEbSLm_k6q69EKvbzxx/exec",   // the Basan Co TikTok helper's Apps Script web app URL (ends in /exec)
  redirectUri: "https://basanco.github.io/tiktok/",
  scopes: "user.info.basic,video.upload,video.publish,user.info.stats,video.list"
};

/* Basan Co Pinterest tool settings. Safe to publish: the app ID is public in every Pinterest sign-in link,
   and the app secret lives only in the Apps Script helper's Script Properties. */
window.BASANCO_PINTEREST = {
  appId: "1653801",       // App ID of "Basan Co Pin Publisher" (My apps on developers.pinterest.com)
  helperUrl: "https://script.google.com/macros/s/AKfycbzS2sR7aJEAZS_hVzF6432hhrGW0Wu8jIuds3pkMb--ULcHZwJfdh5Faw1TC7-fj6b0jw/exec",   // the Basan Co Pinterest helper's Apps Script web app URL (ends in /exec)
  redirectUri: "https://basanco.github.io/pinterest/",
  scopes: "user_accounts:read,boards:read,boards:write,pins:read,pins:write"
};

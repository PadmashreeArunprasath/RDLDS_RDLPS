let polling = false;

chrome.tabs.onUpdated.addListener(async (tabId, changeInfo, tab) => {
  if (
    changeInfo.status === "complete" &&
    tab.url &&
    tab.url.includes("chatgpt.com/") &&
    !polling
  ) {
    console.log("Entered ChatGPT, notifying Flask...");

    // Notify Flask we entered ChatGPT
    await fetch("http://127.0.0.1:5000/notify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: tab.url })
    });

    // Begin polling for prediction result
    polling = true;
    const interval = setInterval(async () => {
      try {
        const response = await fetch("http://127.0.0.1:5000/status");
        const data = await response.json();

        if (data.prediction === "Sensitive") {
          console.log("Sensitive data detected! Redirecting...");
          await chrome.storage.local.set({ blockedUrl: tab.url });
          const redirectUrl = chrome.runtime.getURL("redirect.html");
          chrome.tabs.update(tabId, { url: redirectUrl });
          clearInterval(interval);
          polling = false;
        } else if (data.prediction === "Not Sensitive") {
          console.log("No sensitive data detected yet.");
        }
      } catch (err) {
        console.error("Error polling Flask server:", err);
      }
    }, 3000); // poll every 3s
  }
});

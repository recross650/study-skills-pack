// Run in the authenticated, read-only https://task.yungu.org/umiTask#/task page.
// It only reads visible task cards and returns de-identified JSON. No clicks,
// form submissions, credentials, cookies, profile fields or login tickets.
(() => {
  const cards = Array.from(
    document.querySelectorAll('[class*="tabCard"][class*="studentCard"]')
  );
  const records = cards.map((card) => {
    const get = (selector) =>
      ((card.querySelector(selector) || {}).innerText || "").trim();
    const description = get('[class*="desc"]')
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);
    const deadlineDisplay = get('[class*="deadTime"]');
    const deadlineMatch = deadlineDisplay.match(/\d{2}-\d{2} \d{2}:\d{2}/);
    const cleanIcon = (value) =>
      value.replace(/^[^A-Za-z0-9\u4e00-\u9fff]+/, "");
    return {
      title: get('[class*="title"]'),
      course: cleanIcon(description[0] || ""),
      estimated: cleanIcon(description[1] || ""),
      assigned: get('[class*="time"]'),
      deadline: deadlineMatch ? deadlineMatch[0] : deadlineDisplay,
      urgency: deadlineDisplay
        .replace(deadlineMatch ? deadlineMatch[0] : "", "")
        .trim(),
      status: get('[class*="status"]'),
    };
  });
  return JSON.stringify({ count: records.length, records });
})();

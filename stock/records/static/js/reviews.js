// Submits the review form without reloading the page
document.addEventListener("submit", async (event) => {
  const reviews = event.target.closest("#reviews");
  if (!reviews) return;
  event.preventDefault();

  if (reviews.inert) return;
  reviews.inert = true;
  try {
    const response = await fetch(event.target.action, {
      method: "POST",
      headers: { "X-Requested-With": "XMLHttpRequest" },
      body: new FormData(event.target),
    });
    if (!response.ok) throw new Error(response.statusText);
    reviews.outerHTML = await response.text();
  } catch (error) {
    console.warn(error);
  } finally {
    reviews.inert = false;
  }
});

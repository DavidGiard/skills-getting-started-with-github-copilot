document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("book-form");
  const list = document.getElementById("book-list");
  const filter = document.getElementById("filter");
  const message = document.getElementById("message");
  const cancel = document.getElementById("cancel-button");
  const fields = ["title", "author", "status", "date_started", "date_finished", "rating", "review", "notes"];
  let books = [];
  let editingId = null;

  function resetForm() {
    form.reset();
    editingId = null;
    document.getElementById("form-title").textContent = "Add a book";
    document.getElementById("save-button").textContent = "Add book";
    cancel.hidden = true;
  }

  function renderBooks() {
    list.replaceChildren();
    const visible = books.filter((book) => filter.value === "all" || book.status === filter.value);
    if (!visible.length) {
      const empty = document.createElement("p");
      empty.textContent = "No books in this list yet.";
      list.appendChild(empty);
      return;
    }

    visible.forEach((book) => {
      const card = document.createElement("article");
      card.className = "book-card";
      const title = document.createElement("h3");
      title.textContent = book.title;
      card.appendChild(title);
      const details = [
        ["Author", book.author],
        ["Status", book.status],
        ["Started", book.date_started],
        ["Finished", book.date_finished],
        ["Rating", book.rating == null ? null : `${book.rating}/10`],
        ["Review", book.review],
        ["Why I want to read it", book.notes],
      ];
      details.forEach(([label, value]) => {
        if (!value) return;
        const paragraph = document.createElement("p");
        const strong = document.createElement("strong");
        strong.textContent = `${label}: `;
        paragraph.append(strong, document.createTextNode(value));
        card.appendChild(paragraph);
      });

      const actions = document.createElement("div");
      actions.className = "actions";
      const edit = document.createElement("button");
      edit.type = "button";
      edit.textContent = "Edit";
      edit.setAttribute("aria-label", `Edit ${book.title}`);
      edit.addEventListener("click", () => {
        editingId = book.id;
        fields.forEach((field) => { form.elements[field].value = book[field] ?? ""; });
        document.getElementById("form-title").textContent = "Edit book";
        document.getElementById("save-button").textContent = "Save changes";
        cancel.hidden = false;
        message.textContent = "";
        document.getElementById("title").focus();
      });
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "secondary";
      remove.textContent = "Delete";
      remove.setAttribute("aria-label", `Delete ${book.title}`);
      remove.addEventListener("click", async () => {
        if (!window.confirm(`Delete "${book.title}"?`)) return;
        try {
          const response = await fetch(`/books/${book.id}`, { method: "DELETE" });
          if (!response.ok) throw new Error();
          if (editingId === book.id) resetForm();
          books = books.filter((item) => item.id !== book.id);
          renderBooks();
          message.textContent = "Book deleted.";
        } catch {
          message.textContent = "Could not delete the book. Please try again.";
        }
      });
      actions.append(edit, remove);
      card.appendChild(actions);
      list.appendChild(card);
    });
  }

  async function loadBooks() {
    const response = await fetch("/books");
    if (!response.ok) throw new Error();
    books = await response.json();
    renderBooks();
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const book = {};
    fields.forEach((field) => { book[field] = form.elements[field].value || null; });
    if (book.rating !== null) book.rating = Number(book.rating);
    if (book.date_started && book.date_finished && book.date_finished < book.date_started) {
      message.textContent = "Date finished cannot be before date started.";
      return;
    }
    try {
      const response = await fetch(editingId === null ? "/books" : `/books/${editingId}`, {
        method: editingId === null ? "POST" : "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(book),
      });
      if (!response.ok) throw new Error();
      const saved = await response.json();
      books = [saved, ...books.filter((item) => item.id !== saved.id)];
      renderBooks();
      resetForm();
      message.textContent = "Book saved.";
    } catch {
      message.textContent = "Could not save the book. Please check the fields and try again.";
    }
  });
  cancel.addEventListener("click", () => {
    resetForm();
    message.textContent = "";
  });
  filter.addEventListener("change", renderBooks);
  loadBooks().catch(() => { list.textContent = "Could not load books. Please refresh the page."; });
});

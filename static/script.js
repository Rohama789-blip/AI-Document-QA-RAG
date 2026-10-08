// =====================================================
// UPLOAD
// =====================================================

async function uploadFiles() {

    console.log("UPLOAD BUTTON CLICKED");

    const input = document.getElementById("pdfFiles");
    const status = document.getElementById("uploadStatus");

    if (!input) {
        console.error("pdfFiles input not found");
        return;
    }

    if (!status) {
        console.error("uploadStatus not found");
        return;
    }

    if (input.files.length === 0) {

        status.innerText =
            "⚠️ Please select a PDF, TXT or MD file.";

        return;
    }

    const file = input.files[0];

    console.log("Selected file:", file.name);

    const formData = new FormData();

    // IMPORTANT
    formData.append("file", file);

    status.innerText =
        "⏳ Uploading and indexing...";

    try {

        const response = await fetch(
            "/upload",
            {
                method: "POST",
                body: formData
            }
        );

        console.log(
            "Upload HTTP status:",
            response.status
        );

        const data = await response.json();

        console.log(
            "Upload response:",
            data
        );

        if (data.success) {

            const chunks =
                data.stats?.chunks ?? 0;

            status.innerText =
                "✅ " +
                data.message +
                " Chunks: " +
                chunks;

            const chunkCount =
                document.getElementById("chunkCount");

            if (chunkCount) {
                chunkCount.innerText = chunks;
            }

        } else {

            status.innerText =
                "❌ " +
                (data.message || "Upload failed.");
        }

    } catch (error) {

        console.error(
            "UPLOAD ERROR:",
            error
        );

        status.innerText =
            "❌ Upload error: " +
            error.message;
    }
}


// =====================================================
// ASK QUESTION
// =====================================================

async function askQuestion() {

    const input =
        document.getElementById("question");

    const chat =
        document.getElementById("chat");

    const mode =
        document.getElementById("promptMode");

    if (!input) return;

    const question =
        input.value.trim();

    if (!question) return;


    // User message
    const userDiv =
        document.createElement("div");

    userDiv.className =
        "message user-message";

    userDiv.innerHTML = `
        <div class="message-label">YOU</div>
        <div class="message-content"></div>
    `;

    userDiv.querySelector(
        ".message-content"
    ).textContent = question;

    chat.appendChild(userDiv);


    input.value = "";


    // Loading
    const loading =
        document.createElement("div");

    loading.className =
        "message assistant-message";

    loading.innerHTML = `
        <div class="message-label">DOC AI</div>
        <div class="message-content">
            ⏳ Thinking...
        </div>
    `;

    chat.appendChild(loading);


    try {

        const params =
            new URLSearchParams();

        params.append(
            "question",
            question
        );

        params.append(
            "prompt_mode",
            mode ? mode.value : "zero-shot"
        );


        const response =
            await fetch(
                "/ask?" + params.toString(),
                {
                    method: "POST"
                }
            );


        const data =
            await response.json();


        loading.remove();


        const aiDiv =
            document.createElement("div");

        aiDiv.className =
            "message assistant-message";

        aiDiv.innerHTML = `
            <div class="message-label">DOC AI</div>
            <div class="message-content"></div>
        `;


        const content =
            aiDiv.querySelector(
                ".message-content"
            );


        if (data.success) {

            content.textContent =
                data.answer;

            showSources(
                data.sources || []
            );

        } else {

            content.textContent =
                "⚠️ " +
                (data.message || "No answer found.");
        }


        chat.appendChild(aiDiv);

        chat.scrollTop =
            chat.scrollHeight;

    } catch (error) {

        loading.remove();

        console.error(
            "ASK ERROR:",
            error
        );

        const errorDiv =
            document.createElement("div");

        errorDiv.className =
            "message assistant-message";

        errorDiv.innerHTML = `
            <div class="message-label">DOC AI</div>
            <div class="message-content">
                ❌ ${error.message}
            </div>
        `;

        chat.appendChild(errorDiv);
    }
}


// =====================================================
// SOURCES
// =====================================================

function showSources(sources) {

    const container =
        document.getElementById("sources");

    if (!container) return;

    container.innerHTML = "";

    if (!sources.length) return;


    const title =
        document.createElement("div");

    title.className =
        "sources-title";

    title.innerText =
        "Retrieved Sources";

    container.appendChild(title);


    sources.forEach(
        (source, index) => {

            const div =
                document.createElement("div");

            div.className =
                "source-card";

            div.innerHTML = `
                <strong>
                    ${source.source || "Unknown"}
                </strong>

                <small>
                    Page: ${source.page || 1}
                    |
                    Chunk: ${source.chunk || 0}
                    |
                    Similarity: ${source.similarity ?? 0}
                </small>

                <p>
                    ${source.text || ""}
                </p>
            `;

            container.appendChild(div);
        }
    );
}


// =====================================================
// CLEAR
// =====================================================

async function clearKnowledge() {

    if (
        !confirm(
            "Clear the complete knowledge base?"
        )
    ) {
        return;
    }

    try {

        const response =
            await fetch(
                "/clear",
                {
                    method: "DELETE"
                }
            );

        const data =
            await response.json();

        if (data.success) {

            const count =
                document.getElementById(
                    "chunkCount"
                );

            if (count) {
                count.innerText = "0";
            }

            const status =
                document.getElementById(
                    "uploadStatus"
                );

            if (status) {
                status.innerText =
                    "✅ Knowledge base cleared.";
            }

            const sources =
                document.getElementById(
                    "sources"
                );

            if (sources) {
                sources.innerHTML = "";
            }

        } else {

            alert(
                data.message ||
                "Clear failed."
            );
        }

    } catch (error) {

        console.error(error);

        alert(
            "Clear error: " +
            error.message
        );
    }
}


// =====================================================
// ENTER KEY
// =====================================================

function handleKey(event) {

    if (
        event.key === "Enter" &&
        !event.shiftKey
    ) {

        event.preventDefault();

        askQuestion();
    }
}
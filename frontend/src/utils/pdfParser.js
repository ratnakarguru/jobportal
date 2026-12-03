
import {
  getDocument,
  GlobalWorkerOptions
} from "pdfjs-dist";

import workerUrl from
  "pdfjs-dist/build/pdf.worker.min.mjs?url";

GlobalWorkerOptions.workerSrc = workerUrl;

export async function extractPdfText(file) {
  const buffer = await file.arrayBuffer();

  const task = getDocument({
    data: new Uint8Array(buffer),
    isEvalSupported: false
  });

  try {
    const pdf = await task.promise;
    let text = "";

    const pages = Math.min(pdf.numPages, 20);

    for (let i = 1; i <= pages; i++) {
      const page = await pdf.getPage(i);
      const content = await page.getTextContent();

      for (const item of content.items) {
        if ("str" in item) {
          text += item.str;
          text += item.hasEOL ? "\n" : " ";
        }
      }

      text += "\n";

      if (text.length >= 30000) break;
    }

    return text.slice(0, 30000).trim();

  } finally {
    await task.destroy();
  }
}

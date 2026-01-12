# Email Templates for External Data Requests

> beacon-benchmark 프로젝트에서 필요한 외부 데이터 요청 이메일 템플릿
> 이 파일은 .gitignore에 포함 권장

---

## 1. Word Timing Files (Gentle Alignment)

**To:** Sam Nastase (sam.nastase@gmail.com)
**Subject:** Request for Gentle word timing files - Narratives fMRI dataset

Dear Dr. Nastase,

I hope this email finds you well. My name is [Your Name], and I am a [position] at [Institution], working on the BEACON (Brain Encoding Analysis through COmputational Neural networks) benchmarking project.

I am writing to request access to the Gentle forced-alignment word timing files for the Narratives fMRI dataset (ds002345). We are developing benchmark tasks for evaluating foundation models on naturalistic language comprehension, and word-level timing information would enable important semantic and phonological prediction tasks.

From reviewing your `get_words.py` script, I understand the alignment files are stored in JSON format (align.json) in the `stimuli/gentle/` directory on your server. These files appear to contain:
- Word-level onset and offset times
- Phoneme alignments
- Success/failure status for each word

Would it be possible to share these alignment files? We would be happy to:
1. Properly cite your data descriptor paper (Nastase et al., 2021, Scientific Data)
2. Acknowledge your contribution in any resulting publications
3. Share our benchmark results with you

Thank you for creating and sharing this valuable dataset. I look forward to hearing from you.

Best regards,
[Your Name]
[Your Institution]
[Your Email]

---

## 2. Event Boundary Annotations

**To:** Avital Hahamy
**Subject:** Request for event boundary annotations - Narratives dataset

Dear Dr. Hahamy,

I am writing regarding your excellent Nature Neuroscience paper "The human brain reactivates context-specific past information at event boundaries of naturalistic experiences" (Hahamy et al., 2023).

I am working on the BEACON benchmark project, which aims to evaluate foundation models for fMRI analysis on naturalistic paradigms. We are particularly interested in event segmentation tasks, and your event boundary annotations for the Narratives fMRI dataset would be invaluable.

Specifically, I am interested in:
1. Event boundary timestamps (TR-level labels)
2. The story stimuli you used from the Narratives dataset
3. Any additional annotations (e.g., scene categories, semantic content)

Your paper mentions that "event boundaries were defined as TRs in which scenes transitioned." Would you be willing to share these annotations for use in our benchmark?

We would:
- Properly cite your Nature Neuroscience paper
- Acknowledge your contribution in benchmark documentation
- Share our evaluation results

Thank you for considering this request. Your work on event segmentation is foundational to understanding temporal structure in narrative comprehension.

Best regards,
[Your Name]
[Your Institution]
[Your Email]

---

## Status

| Request | Recipient | Status | Date Sent |
|---------|-----------|--------|-----------|
| Gentle word timing | Sam Nastase | Draft | - |
| Event boundaries | Avital Hahamy | Draft | - |

---

*Created: 2026-01-06*

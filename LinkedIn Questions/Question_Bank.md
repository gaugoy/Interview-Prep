# LinkedIn Interview Questions — Question Bank
### [← LinkedIn Questions index](./README.md)

Every question in this folder, one line each, with the company where it was asked (when the post names one).

## [RAG](./04_RAG.md) — 33 Q
1. (Easy) [What is RAG, and why do we need it?](./04_RAG.md#q1) — General
2. (Easy) [RAG vs. fine-tuning: when would you choose which?](./04_RAG.md#q2) — General
3. (Medium) [Explain the complete RAG architecture.](./04_RAG.md#q3) — General
4. (Easy) [How do you decide chunk size and chunk overlap?](./04_RAG.md#q4) — General
5. (Medium) [How do you reduce hallucinations in RAG?](./04_RAG.md#q5) — General
6. (Hard) [How would you scale RAG from 100 queries to 100K+ queries?](./04_RAG.md#q6) — General
7. (Hard) [How do you design caching, monitoring and multi-tenancy for a RAG system?](./04_RAG.md#q7) — General
8. (Hard) [A RAG answer is wrong even though the correct document exists. How do you debug it?](./04_RAG.md#q8) — General
9. (Medium) [What is the difference between bi-encoders and cross-encoders?](./04_RAG.md#q9) — General
10. (Medium) [When is hybrid search better than pure vector search?](./04_RAG.md#q10) — General
11. (Medium) [How do you improve poor retrieval quality?](./04_RAG.md#q11) — General
12. (Medium) [How do you handle questions when the answer isn't in the knowledge base?](./04_RAG.md#q12) — General
13. (Medium) [How do you evaluate retriever performance?](./04_RAG.md#q13) — General
14. (Hard) [How would you know your RAG system improved?](./04_RAG.md#q14) — General
15. (Hard) [A RAG chatbot takes 8 seconds per answer and costs too much. How do you make it fast and cheap?](./04_RAG.md#q15) — General
16. (Medium) [You've chunked your documents for a chatbot. Which indexing algorithm will you use (flat, IVF, HNSW, DiskANN), and why? Is cosine similarity an index?](./04_RAG.md#q16) — Interview (company not named)
17. (Medium) [How do you update or delete documents in a vector database?](./04_RAG.md#q17) — **EY**
18. (Medium) [How do you choose an embedding model and a vector database for a project?](./04_RAG.md#q18) — **Cognizant**
19. (Hard) [How do you process documents containing images, charts and graphs for a RAG system?](./04_RAG.md#q19) — **Deloitte India**
20. (Easy) [Why do you need a vector database in a RAG architecture?](./04_RAG.md#q20) — **Wipro**
21. (Medium) [A chatbot has given an answer. How do you know it is correct and complete?](./04_RAG.md#q21) — General
22. (Hard) [If your retriever misses a relevant chunk because it ranks below the top-k, how do you detect and fix the incomplete answer?](./04_RAG.md#q22) — General
23. (Medium) [Why do some embedding models need different prefixes or input types for queries versus documents?](./04_RAG.md#q23) — General
24. (Hard) [How much storage do 100 million chunk vectors need, and how would you reduce it?](./04_RAG.md#q24) — General
25. (Hard) [When and how should you fine-tune an embedding model?](./04_RAG.md#q25) — General
26. (Medium) [When is naive RAG enough, and when should you move to Corrective RAG, Self-RAG or Agentic RAG?](./04_RAG.md#q26) — General
27. (Medium) [When would you use a vector database like Pinecone or Weaviate instead of a relational database like PostgreSQL, and what changes about the query model?](./04_RAG.md#q27) — General
28. (Easy) [Why do we need a reranker in a RAG pipeline?](./04_RAG.md#q28) — General
29. (Medium) [When would you use query transformation in a RAG pipeline?](./04_RAG.md#q29) — General
30. (Medium) [Why do embeddings work?](./04_RAG.md#q30) — General
31. (Medium) [What document chunking strategies exist, and how do you choose one for a given use case?](./04_RAG.md#q31) — **Cognizant India**
32. (Hard) [A RAG application's performance has dropped over time. How would you troubleshoot it?](./04_RAG.md#q32) — **PwC**
33. (Medium) [If retrieval is correct but the LLM still hallucinates, what would you investigate?](./04_RAG.md#q33) — Interview (company not named)

## [ML System Design](./06_ML_System_Design.md) — 16 Q
1. (Hard) [Design a recommender system.](./06_ML_System_Design.md#q1) — **LinkedIn**
2. (Medium) [How would you design a retrieval-based system for handling employee records?](./06_ML_System_Design.md#q2) — **LinkedIn**
3. (Hard) [Design an enterprise chatbot that answers questions from complex PDFs with tables, images, scanned pages and charts.](./06_ML_System_Design.md#q3) — General
4. (Hard) [Design a newsfeed system.](./06_ML_System_Design.md#q4) — **LinkedIn**
5. (Hard) [Design a real-time intrusion-detection pipeline.](./06_ML_System_Design.md#q5) — **LinkedIn**
6. (Hard) [Design a distributed A/B testing framework.](./06_ML_System_Design.md#q6) — **LinkedIn**
7. (Medium) [How would you design a resume-matching and ranking system?](./06_ML_System_Design.md#q7) — **EY**
8. (Hard) [Design an image-generation system (e.g. a Ghibli-style image generator), covering prompt ingestion, model selection, GPU inference, cost control and abuse prevention.](./06_ML_System_Design.md#q8) — **Microsoft**
9. (Hard) [Design a real-time serving path where an LLM call and a recommendation model both feed a single response within a tight latency budget. What would you cache and what would you never cache?](./06_ML_System_Design.md#q9) — **Netflix**
10. (Medium) [In a low-latency, high-throughput AI system, what breaks first at 10x traffic?](./06_ML_System_Design.md#q10) — General
11. (Medium) [Cloud vs on-device inference: how do you weigh the privacy, latency and power trade-offs?](./06_ML_System_Design.md#q11) — **Qualcomm**
12. (Hard) [Design a demand-forecasting system for dark stores.](./06_ML_System_Design.md#q12) — **Amazon**
13. (Hard) [Design a real-time fraud detection system that handles thousands of transactions per second.](./06_ML_System_Design.md#q13) — **JPMorgan Chase**
14. (Medium) [Design an AI-powered financial research assistant using RAG.](./06_ML_System_Design.md#q14) — **JPMorgan Chase**
15. (Hard) [Design a cashback system for Swiggy.](./06_ML_System_Design.md#q15) — **Swiggy**
16. (Medium) [Draw and explain an end-to-end ML pipeline, including its components and data flow.](./06_ML_System_Design.md#q16) — **Bain & Company**

# Execution failures and verified recovery

These are historical failures, not hidden successful experiments. Original logs remain in runs/phase3.

- Initial managed-network model access failed before TLS. The owner subsequently ran the legitimate separate Python 3.12 setup and public model downloads outside that restricted execution context. Security controls were not disabled.
- The owner reported a Windows symlink privilege error during model setup. Ordinary local snapshot files replaced the symlink-dependent download path; completed cached files were reused.
- A duplicate MiniLM adaptation attempt was detected and only the duplicate workers were stopped; original completed trial evidence was retained and exact development parity was verified.
- The first offline reconstruction searched only the default pip cache and missed the project cache. Searching both caches recovered the pinned wheels. A later 600-second install timeout was retained, then a bounded 1800-second retry completed. Final clean reconstruction passed all software tests.
- Full BERTopic initially produced infinite c-TF-IDF weights for absent shared-vocabulary columns. The correction keeps the package formula on supported terms and assigns zero to unsupported terms. Initial import-order and NumPy integer cache-serialization errors were corrected before successful topic execution. Failed logs are retained as full_topics_attempt*.log and topic_queue_attempt*.log.
- The first focused weighting test used a sparse matrix that the upstream transform normalized in place. The test was corrected to use an independent input copy. Its initial one-failure/four-pass result and final five-pass result are both retained.
- The notebook executed but initially logged a read-only IPython history error. History was moved inside the workspace. A Windows ZMQ event-loop warning was then resolved with the supported selector policy. The final notebook execution finished cleanly; notebook_final_clean.log contains the success line.

Final software outcomes are recorded in the handoff and JUnit XML. Scientific negative findings are not software failures: adaptation generalization and incremental business value were not established. Human annotations and sharing permission remain separate owner tasks.

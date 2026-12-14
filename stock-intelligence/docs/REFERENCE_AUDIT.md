# Bibliography audit and use in the MethodStock paper

The researcher's uploaded bibliography is a useful source map, but some entries contain placeholder identifiers, duplicate records, incomplete publication details, or inaccurate descriptions. This audit separates sources that can be cited after checking the original publication from entries that need correction. The supplied notes are not a substitute for reading the actual paper.

## Strong, directly relevant sources

1. **Bradley, D., Hanousek, J., Jame, R., & Xiao, Z. (2024).** Place your bets? The value of investment research on Reddit's WallStreetBets. *The Review of Financial Studies, 37*(5), 1409–1459. https://doi.org/10.1093/rfs/hhad098  
   Use for the informativeness of user-generated investment research and its changing value around the GameStop event. Do not generalize the result to Finnhub corporate news headlines: the information source and construct differ.

2. **Bryzgalova, S., Pavlova, A., & Sikorskaya, T. (2023).** Retail trading in options and the rise of the big three wholesalers. *The Journal of Finance, 78*(6), 3465–3514. https://doi.org/10.1111/jofi.13285  
   Use for retail option-market structure, routing, spreads, and transaction-cost context. The duplicate DOI ending in .13279 in the supplied bibliography should be corrected to .13285.

3. **Murray, S., Xia, Y., & Xiao, H. (2024).** Charting by machines. *Journal of Financial Economics, 153*, Article 103791. https://doi.org/10.1016/j.jfineco.2024.103791  
   Use for evidence that historical price-chart information can contain predictive information. This is not the same as the fixed five-component technical score in this repository.

4. **Tan, W. L., Roberts, S., & Zohren, S. (2024).** Deep learning for options trading: An end-to-end approach. In *Proceedings of the 5th ACM International Conference on AI in Finance* (pp. 487–495). https://doi.org/10.1145/3677052.3698624  
   Use as a comparison with sophisticated end-to-end options machine learning. The current MethodStock strategy is not this model and does not use its trained architecture.

5. **de Silva, T., So, E. C., & Smith, K. (2026).** Losing is optional: Retail option trading and expected announcement volatility. *Review of Finance, 30*(2), 489–535. https://doi.org/10.1093/rof/rfaf052  
   Use for the importance of implied/expected volatility, spreads, and the distinction between predicting direction and earning net option returns. Earlier working-paper versions exist; cite the published 2026 journal version if using its journal pagination.

6. **Li, J., & Li, Z. (2026).** Sentiment, social media and meme stock return predictability. *Review of Behavioral Finance, 18*(2), 97–116. https://doi.org/10.1108/RBF-05-2025-0212  
   Use to motivate source-specific sentiment and different prediction horizons. It studies Reddit-derived meme-stock indices and Bloomberg/Google sentiment measures, not Finnhub headlines.

7. **Gu, S., Kelly, B., & Xiu, D. (2020).** Empirical asset pricing via machine learning. *The Review of Financial Studies, 33*(5), 2223–2273. https://doi.org/10.1093/rfs/hhaa009  
   Use for broader machine-learning asset-pricing context, not as a direct validation of this deterministic signal.

8. **Hochreiter, S., & Schmidhuber, J. (1997).** Long short-term memory. *Neural Computation, 9*(8), 1735–1780. https://doi.org/10.1162/neco.1997.9.8.1735  
   Use only if explaining LSTM architectures as background/future work. The current application does not implement an LSTM.

9. **Araci, D. (2019).** FinBERT: Financial sentiment analysis with pre-trained language models. arXiv:1908.10063. https://arxiv.org/abs/1908.10063  
   Use to explain financial-domain NLP as an alternative to a hand-built lexicon. The current news score is not FinBERT.

10. **Tetlock, P. C. (2007).** Giving content to investor sentiment: The role of media in the stock market. *The Journal of Finance, 62*(3), 1139–1168. https://doi.org/10.1111/j.1540-6261.2007.01232.x  
    Use for media tone and market behavior.

11. **Antweiler, W., & Frank, M. Z. (2004).** Is all that talk just noise? The information content of Internet stock message boards. *The Journal of Finance, 59*(3), 1259–1294. https://doi.org/10.1111/j.1540-6261.2004.00662.x  
    Use for message-board sentiment/activity and the distinction between statistical significance and economic usefulness.

12. **Sprenger, T. O., Tumasjan, A., Sandner, P. G., & Welpe, I. M. (2014).** Tweets and trades: The information content of stock microblogs. *European Financial Management, 20*(5), 926–957. https://doi.org/10.1111/j.1468-036X.2013.12007.x  
    Use for social-media sentiment, posting activity, and trading outcomes.

13. **Baker, M., & Wurgler, J. (2006).** Investor sentiment and the cross-section of stock returns. *The Journal of Finance, 61*(4), 1645–1680. https://doi.org/10.1111/j.1540-6261.2006.00885.x  
    Use for investor sentiment theory. The supplied bibliography's description of a financial dictionary/word-list method does not describe this paper; do not attribute a finance lexicon to Baker and Wurgler.

14. **Jegadeesh, N., & Wu, D. (2013).** Word power: A new approach for content analysis. *Journal of Financial Economics, 110*(3), 712–729. https://doi.org/10.1016/j.jfineco.2013.08.018  
    Use for systematic financial-text content analysis and weighted word features.

15. **Da, Z., Engelberg, J., & Gao, P. (2011).** In search of attention. *The Journal of Finance, 66*(5), 1461–1499. https://doi.org/10.1111/j.1540-6261.2011.01679.x  
    Use to distinguish investor attention from sentiment polarity.

16. **Fischer, T., & Krauss, C. (2018).** Deep learning with long short-term memory networks for financial market predictions. *European Journal of Operational Research, 270*(2), 654–669. https://doi.org/10.1016/j.ejor.2017.11.052  
    Verify the DOI suffix against the publisher record before final submission; the supplied bibliography truncates it.

17. **Sezer, O. B., Gudelek, M. U., & Özbayoglu, A. M. (2020).** Financial time series forecasting with deep learning: A systematic literature review: 2005–2019. *Applied Soft Computing, 90*, Article 106181. https://doi.org/10.1016/j.asoc.2020.106181  
    Use for the broader review of deep-learning methods and their limitations.

## Entries requiring correction or verification before citation

- Rajashree, R., Dinesh, D., & Dharshin, S. (2025), *AI-Driven Forecasting for Options Trading Using Deep Learning*. The publisher record exists and gives DOI 10.5220/0014527900005024. Verify the author initials and proceedings details against the published PDF before final APA formatting.
- Liu, H., Lin, Z., & Rojas, R. (2025), *Enhancing Trading Performance Through Sentiment Analysis with Large Language Models: Evidence from the S&P 500*. The correct arXiv record is https://arxiv.org/abs/2507.09739; the supplied 2507.00000 identifier is incorrect.
- de Silva et al. (2023) in the supplied list is a working-paper version. Prefer the published 2026 *Review of Finance* citation above, and do not duplicate it as a separate independent study.
- Tan et al. (2023) with DOI 10.48550/arXiv.2303.00000 appears to be an incorrect/placeholder record. Prefer the verified 2024 ACM proceedings citation above.
- Akinleye & Ray (2024), *Correlating social media sentiment with stock market volatility*, has incomplete publication information and an unfinished source field in the supplied bibliography. Do not cite until the original source, authors, venue, and stable URL are verified.
- Kang (2024) with arXiv identifier 2512.14134 has a year/identifier mismatch and needs verification.
- Chen, Peng, & Zhou (2025), SSRN 4806692, is a working paper. Verify the author/title/version and read the paper before relying on the supplied summary.
- Bellucci, Preston, & Soe (2019), S&P MidCap 400 report: obtain the original S&P Dow Jones Indices PDF and complete the exact title/date/publisher citation.
- Adeoye (2024) is a methodology article, not evidence about stock-market signal performance. Verify journal indexing and source quality before using it to justify statistical tests.
- Team Topstep (2026) and Taibbi (2025) are non-peer-reviewed background sources and are not needed to establish the finance research gap.
- Duplicate entries for Bryzgalova et al. should be consolidated.

## How the bibliography maps to this actual project

The strongest literature supports four points: (1) online investment research and sentiment may contain information but its usefulness varies by source and period; (2) option trading costs and volatility can overwhelm directional prediction; (3) historical price information may contain predictive information, but sophisticated machine-learning results do not validate a simple fixed technical score; and (4) financial text can be scored with domain-specific NLP, but the present implementation uses a transparent phrase lexicon rather than FinBERT or an LLM.

The repository currently implements Finnhub company news + a fixed lexicon, and daily OHLCV indicators + fixed rules. It does not implement Reddit ingestion, FinBERT, GPT, LSTM, or end-to-end learned option-position models. The final paper must accurately describe the implemented method, not the more advanced approaches discussed in the bibliography.

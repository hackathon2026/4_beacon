"""Word embedding preprocessing for BEACON.

Handles loading and preprocessing of word embeddings (GloVe, BERT)
for timeseries prediction tasks.

Based on:
- Li et al. (2022) Scientific Data: Le Petit Prince dataset
- Schrimpf et al. (2021) PNAS: Multi-token averaging
- Caucheteux & King (2022) Comms Bio: PCA dimensionality reduction
"""

from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import numpy as np
import pandas as pd


def parse_numpy_string(s: str) -> np.ndarray:
    """Parse numpy-style string to array.

    Handles the format used in Le Petit Prince embedding files:
    "[ 3.2610e-01  1.2067e-01 -2.0169e-01 ...]"

    Args:
        s: String representation of numpy array

    Returns:
        1D numpy array
    """
    # Remove brackets and newlines
    s = s.replace('[', '').replace(']', '').replace('\n', ' ')
    # Split by whitespace and convert
    values = [float(x) for x in s.split() if x]
    return np.array(values)


def load_glove_embeddings(
    annotation_dir: Union[str, Path],
    language: str = 'EN',
) -> Tuple[np.ndarray, pd.DataFrame]:
    """Load GloVe embeddings from Le Petit Prince dataset.

    Args:
        annotation_dir: Path to annotation directory
        language: Language code (EN, CN, FR)

    Returns:
        Tuple of (embeddings, word_df):
        - embeddings: (n_words, 300) array
        - word_df: DataFrame with word, onset, offset, section info
    """
    annotation_dir = Path(annotation_dir)

    # Load GloVe file
    glove_path = annotation_dir / f'lpp{language}_word_embeddings_GloVe.csv'
    if not glove_path.exists():
        raise FileNotFoundError(f"GloVe file not found: {glove_path}")

    glove_df = pd.read_csv(glove_path)
    embeddings = np.array([parse_numpy_string(s) for s in glove_df['GloVe']])

    # Load word information for timing
    word_path = annotation_dir / f'lpp{language}_word_information.csv'
    if not word_path.exists():
        raise FileNotFoundError(f"Word info file not found: {word_path}")

    word_df = pd.read_csv(word_path)

    # Verify alignment
    assert len(embeddings) == len(word_df), \
        f"Embedding count ({len(embeddings)}) != word count ({len(word_df)})"

    return embeddings, word_df


def load_bert_embeddings(
    annotation_dir: Union[str, Path],
    language: str = 'EN',
) -> Tuple[np.ndarray, pd.DataFrame]:
    """Load BERT embeddings from Le Petit Prince dataset.

    Args:
        annotation_dir: Path to annotation directory
        language: Language code (EN, CN, FR)

    Returns:
        Tuple of (embeddings, word_df):
        - embeddings: (n_words, 768) array
        - word_df: DataFrame with word, onset, offset, section info
    """
    annotation_dir = Path(annotation_dir)

    # Load BERT file
    bert_path = annotation_dir / f'lpp{language}_word_embeddings_BERT.csv'
    if not bert_path.exists():
        raise FileNotFoundError(f"BERT file not found: {bert_path}")

    bert_df = pd.read_csv(bert_path)
    embeddings = np.array([parse_numpy_string(s) for s in bert_df['BERT']])

    # Load word information for timing
    word_path = annotation_dir / f'lpp{language}_word_information.csv'
    word_df = pd.read_csv(word_path)

    assert len(embeddings) == len(word_df), \
        f"Embedding count ({len(embeddings)}) != word count ({len(word_df)})"

    return embeddings, word_df


def align_embeddings_to_trs(
    embeddings: np.ndarray,
    word_df: pd.DataFrame,
    section: int,
    n_trs: int,
    tr: float = 2.0,
) -> np.ndarray:
    """Align word embeddings to fMRI TR resolution.

    Based on Schrimpf et al. (2021) PNAS:
    - Map each word's onset to corresponding TR
    - Average embeddings of words within same TR

    Args:
        embeddings: (n_words, embed_dim) word embeddings
        word_df: DataFrame with onset, section columns
        section: Section number (1-9)
        n_trs: Number of TRs in fMRI
        tr: Repetition time in seconds

    Returns:
        (n_trs, embed_dim) aligned embeddings
    """
    embed_dim = embeddings.shape[1]

    # Filter by section
    section_mask = word_df['section'] == section
    section_onsets = word_df.loc[section_mask, 'onset'].values
    section_embeddings = embeddings[section_mask]

    # Collect embeddings per TR
    tr_embeddings = [[] for _ in range(n_trs)]

    for onset, emb in zip(section_onsets, section_embeddings):
        tr_idx = int(onset // tr)
        if 0 <= tr_idx < n_trs:
            tr_embeddings[tr_idx].append(emb)

    # Average per TR (Schrimpf et al. 2021)
    aligned = np.zeros((n_trs, embed_dim))
    for t in range(n_trs):
        if len(tr_embeddings[t]) > 0:
            aligned[t] = np.mean(tr_embeddings[t], axis=0)
        elif t > 0:
            # Carry forward previous value
            aligned[t] = aligned[t - 1]

    return aligned


def apply_pca(
    embeddings: np.ndarray,
    n_components: int = 50,
    pca_model=None,
) -> Tuple[np.ndarray, object]:
    """Apply PCA dimensionality reduction.

    Based on Caucheteux & King (2022) Communications Biology:
    - Reduce high-dimensional embeddings to prevent overfitting
    - 50-100 components typically sufficient

    Args:
        embeddings: (n_samples, embed_dim) embeddings
        n_components: Number of PCA components
        pca_model: Pre-fitted PCA model (optional)

    Returns:
        Tuple of (reduced_embeddings, pca_model)
    """
    from sklearn.decomposition import PCA

    if pca_model is None:
        pca_model = PCA(n_components=n_components)
        reduced = pca_model.fit_transform(embeddings)
    else:
        reduced = pca_model.transform(embeddings)

    return reduced, pca_model


def convolve_embeddings_with_hrf(
    embeddings: np.ndarray,
    tr: float = 2.0,
    hrf_model: str = 'spm',
) -> np.ndarray:
    """Convolve each embedding dimension with HRF.

    Based on Brennan et al. (2016) Cognition:
    - Use SPM canonical double-gamma HRF
    - Apply to each dimension independently

    Args:
        embeddings: (n_trs, embed_dim) aligned embeddings
        tr: Repetition time in seconds
        hrf_model: HRF model ('spm' or 'glover')

    Returns:
        (n_trs, embed_dim) HRF-convolved embeddings
    """
    from scipy.stats import gamma as gamma_dist

    # Generate HRF kernel
    oversampling = 16
    dt = tr / oversampling
    time_length = 32.0
    t = np.arange(0, time_length, dt)

    if hrf_model == 'spm':
        # SPM canonical double-gamma (Brennan et al. 2016)
        peak = gamma_dist.pdf(t, 6.0, scale=1.0)
        undershoot = gamma_dist.pdf(t, 16.0, scale=1.0)
        hrf = peak - undershoot / 6.0
    else:
        # Glover HRF
        peak = gamma_dist.pdf(t, 5.4 / 0.9, scale=0.9)
        undershoot = gamma_dist.pdf(t, 10.8 / 0.9, scale=0.9)
        hrf = peak - undershoot / 6.0

    # Normalize
    hrf = hrf / np.abs(hrf).sum()

    # Convolve each dimension
    n_trs, embed_dim = embeddings.shape
    convolved = np.zeros_like(embeddings)

    for d in range(embed_dim):
        # Upsample, convolve, downsample
        upsampled = np.repeat(embeddings[:, d], oversampling)
        conv_result = np.convolve(upsampled, hrf, mode='full')[:len(upsampled)]
        # Downsample back to TR resolution
        convolved[:, d] = conv_result[::oversampling][:n_trs]

    return convolved


class EmbeddingLoader:
    """Convenience class for loading and preprocessing embeddings.

    Example:
        >>> loader = EmbeddingLoader(annotation_dir, language='EN')
        >>> aligned = loader.get_aligned_embeddings(
        ...     embedding_type='glove',
        ...     section=1,
        ...     n_trs=282,
        ...     n_components=50,
        ...     apply_hrf=True,
        ... )
    """

    def __init__(
        self,
        annotation_dir: Union[str, Path],
        language: str = 'EN',
    ):
        self.annotation_dir = Path(annotation_dir)
        self.language = language

        # Lazy loading
        self._glove_embeddings = None
        self._bert_embeddings = None
        self._word_df = None
        self._pca_models = {}

    @property
    def word_df(self) -> pd.DataFrame:
        if self._word_df is None:
            word_path = self.annotation_dir / f'lpp{self.language}_word_information.csv'
            self._word_df = pd.read_csv(word_path)
        return self._word_df

    def get_glove_embeddings(self) -> np.ndarray:
        if self._glove_embeddings is None:
            self._glove_embeddings, _ = load_glove_embeddings(
                self.annotation_dir, self.language
            )
        return self._glove_embeddings

    def get_bert_embeddings(self) -> np.ndarray:
        if self._bert_embeddings is None:
            self._bert_embeddings, _ = load_bert_embeddings(
                self.annotation_dir, self.language
            )
        return self._bert_embeddings

    def get_aligned_embeddings(
        self,
        embedding_type: str,
        section: int,
        n_trs: int,
        tr: float = 2.0,
        n_components: Optional[int] = 50,
        apply_hrf: bool = True,
        hrf_model: str = 'spm',
    ) -> np.ndarray:
        """Get fully preprocessed embeddings for a section.

        Pipeline:
        1. Load embeddings (GloVe or BERT)
        2. Align to TRs
        3. Apply PCA (optional)
        4. Convolve with HRF (optional)

        Args:
            embedding_type: 'glove' or 'bert'
            section: Section number (1-9)
            n_trs: Number of TRs
            tr: Repetition time
            n_components: PCA components (None to skip)
            apply_hrf: Whether to convolve with HRF
            hrf_model: HRF model type

        Returns:
            (n_trs, embed_dim) preprocessed embeddings
        """
        # Step 1: Load
        if embedding_type == 'glove':
            embeddings = self.get_glove_embeddings()
        elif embedding_type == 'bert':
            embeddings = self.get_bert_embeddings()
        else:
            raise ValueError(f"Unknown embedding type: {embedding_type}")

        # Step 2: Align to TRs
        aligned = align_embeddings_to_trs(
            embeddings, self.word_df, section, n_trs, tr
        )

        # Step 3: PCA
        if n_components is not None:
            cache_key = f"{embedding_type}_{n_components}"
            if cache_key not in self._pca_models:
                # Fit PCA on all sections' aligned embeddings
                all_aligned = []
                for sec in range(1, 10):
                    sec_aligned = align_embeddings_to_trs(
                        embeddings, self.word_df, sec, n_trs, tr
                    )
                    all_aligned.append(sec_aligned)
                all_aligned = np.vstack(all_aligned)
                _, pca = apply_pca(all_aligned, n_components)
                self._pca_models[cache_key] = pca

            aligned, _ = apply_pca(aligned, n_components, self._pca_models[cache_key])

        # Step 4: HRF convolution
        if apply_hrf:
            aligned = convolve_embeddings_with_hrf(aligned, tr, hrf_model)

        return aligned

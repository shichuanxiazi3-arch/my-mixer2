import streamlit as st
import os
import subprocess
import soundfile as sf
import numpy as np

# 画面の設定
st.set_page_config(page_title="音源分離ミキサー", layout="wide")
st.title("🎵 音源分離ミキサー")

st.info("処理には数分かかる場合があります。画面右上のインジケーターが動いている間はお待ちください。")

# ファイルアップローダー
uploaded_file = st.file_uploader("音楽ファイルを選択してください（mp3 / wav）", type=["mp3", "wav"])

if uploaded_file:
    # 処理用のファイル名固定
    input_path = "input_file.mp3"
    with open(input_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    if st.button("分離を開始する"):
        with st.spinner("音源を分離中..."):
            # ボーカルとそれ以外に分離（サーバー負荷を抑える設定）
            result = subprocess.run(["python3", "-m", "demucs.separate", "--two-stems", "vocals", "-n", "htdemucs", input_path], capture_output=True, text=True)
            
            if result.returncode != 0:
                st.error("エラーが発生しました。ファイルが長すぎる可能性があります。")
                st.text(result.stderr)
            else:
                st.success("分離が完了しました。")

        # ファイルの出力先パス
        path = "separated/htdemucs/input_file/"
        
        # ミキサー画面のレイアウト
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🎤 ボーカル")
            v_vol = st.slider("Vocal Volume", 0.0, 2.0, 1.0, key="v_slider")
            if os.path.exists(f"{path}vocals.wav"):
                st.audio(f"{path}vocals.wav")

        with col2:
            st.subheader("🎸 バッキング（コーラス・楽器）")
            n_vol = st.slider("Backing Volume", 0.0, 2.0, 1.0, key="n_slider")
            if os.path.exists(f"{path}no_vocals.wav"):
                st.audio(f"{path}no_vocals.wav")

        st.divider()
        st.caption("※「バッキング」側にコーラスが含まれます。ハモリの確認にはこちらを活用してください。")
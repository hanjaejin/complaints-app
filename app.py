import streamlit as st
from supabase import create_client, Client
import pandas as pd
from collections import Counter

# -------------------------
# 1. Supabase 연결 (Secrets 사용)
# -------------------------
SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# -------------------------
# 2. Streamlit UI
# -------------------------
st.title("📊 민원 분야 추천 시스템")
st.write("검색 키워드를 입력하지 않으면 전체 데이터에서 추천합니다.")

keyword = st.text_input("검색 키워드 입력", "")

# -------------------------
# 3. 검색 로직
# -------------------------
if st.button("검색 실행"):
    with st.spinner("데이터를 검색 중입니다..."):
        try:
            if keyword.strip():
                # 키워드가 있으면 question 컬럼에서 검색
                response = (
                    supabase.table("complaints")
                    .select("category, question")
                    .ilike("question", f"%{keyword}%")
                    .execute()
                )
            else:
                # 키워드 없으면 전체 데이터 조회
                response = (
                    supabase.table("complaints")
                    .select("category, question")
                    .execute()
                )

            if response.data:
                df = pd.DataFrame(response.data)

                # category별 빈도 계산
                counter = Counter(df["category"])
                추천분야, 최빈도 = counter.most_common(1)[0]

                # 결과 출력
                if keyword.strip():
                    st.success(f"✅ '{keyword}' 관련 추천 분야: **{추천분야}** (관련 건수: {최빈도})")
                else:
                    st.success(f"✅ 전체 데이터 기준 추천 분야: **{추천분야}** (관련 건수: {최빈도})")

                # 상세 데이터 표시
                with st.expander("📋 관련 데이터 보기"):
                    st.dataframe(df)
            else:
                st.info("검색 결과가 없습니다.")

        except Exception as e:
            st.error(f"❌ 오류 발생: {e}")

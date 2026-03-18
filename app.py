import streamlit as st
import pandas as pd
import random

# --- 1. 초기 상태 세팅 (Session State) ---
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    
    # 조별 초기 자원 비대칭 분배 (대출원금 항목 추가)
    st.session_state.groups = {
        '1조': {'돌': 15, '나무': 2, '뗀석기': 1, '옥수수': 0, '사과': 0, '바나나': 2, '돈': 0, '대출원금': 0},
        '2조': {'돌': 0, '나무': 12, '뗀석기': 0, '옥수수': 5, '사과': 10, '바나나': 0, '돈': 0, '대출원금': 0},
        '3조': {'돌': 3, '나무': 0, '뗀석기': 0, '옥수수': 15, '사과': 2, '바나나': 10, '돈': 0, '대출원금': 0},
        '4조': {'돌': 5, '나무': 5, '뗀석기': 1, '옥수수': 2, '사과': 15, '바나나': 5, '돈': 0, '대출원금': 0}
    }
    
    # 교차 설계된 미션
    st.session_state.missions = {
        '1조': '사과 10개, 옥수수 5개 모으기',
        '2조': '돌 10개, 바나나 5개 모으기', 
        '3조': '나무 10개, 사과 5개 모으기',  
        '4조': '뗀석기 2개(독점) 모으기'      
    }
    
    # 중앙 시장 인벤토리
    st.session_state.market = {'바나나': 4, '사과': 5, '옥수수': 5, '나무': 3}
    
    # 역사적 교환 비율 (기준가) - 돌발 변수에 의해 실시간 변동 가능
    st.session_state.prices = {'돌': 1, '나무': 2, '옥수수': 3, '사과': 4, '바나나': 5, '뗀석기': 20}
    
    # 발동된 뉴스 기록
    st.session_state.news_history = []

# --- 조별 인벤토리 현황판 함수 ---
def display_inventory():
    st.subheader("📊 실시간 조별 현황")
    df = pd.DataFrame(st.session_state.groups).T
    # 대출원금 항목은 선생님만 참고하기 좋게 맨 뒤로 배치
    st.dataframe(df, use_container_width=True)

# --- 사이드바: 게임 컨트롤 & 선생님 개입 패널 ---
st.sidebar.title("🎮 선생님 컨트롤 패널")

phase_selection = st.sidebar.radio(
    "진행 단계", 
    [
        "1~2. 자원/미션 배분", 
        "3. 자유 물물교환", 
        "4. 정보의 공개 (레몬 시장)", 
        "5. 화폐 도입 및 중앙 시장", 
        "6. 경매 시스템", 
        "7. 결과 및 자산 평가"
    ]
)

st.sidebar.divider()

# [추가 기능 1] 중앙은행 대출 시스템
st.sidebar.subheader("🏦 중앙은행 (대출)")
st.sidebar.caption("자금이 부족한 조에게 자금을 수혈합니다. (게임 종료 시 원금+5% 이자 차감)")
loan_target = st.sidebar.selectbox("대출받을 조", list(st.session_state.groups.keys()))
loan_amount = st.sidebar.number_input("대출 금액", min_value=0, step=5, value=10)
if st.sidebar.button("대출 승인"):
    if loan_amount > 0:
        st.session_state.groups[loan_target]['돈'] += loan_amount
        st.session_state.groups[loan_target]['대출원금'] += loan_amount
        st.sidebar.success(f"{loan_target}에 {loan_amount} 코인 대출 완료!")

st.sidebar.divider()

# [추가 기능 2] 돌발 변수 (뉴스 속보)
st.sidebar.subheader("📰 돌발 변수 (뉴스 속보)")
st.sidebar.caption("외부 충격을 주어 기준 가격을 변동시킵니다.")
news_event = st.sidebar.selectbox(
    "사건 발생",
    [
        "선택하세요",
        "🔥 극심한 가뭄 (옥수수 공급 부족 -> 가격 폭등)",
        "🪓 벌목 기술의 발전 (나무 공급 증가 -> 가격 하락)",
        "🦍 원숭이 떼의 습격 (바나나 품귀 -> 가격 폭등)",
        "📺 사과의 효능 TV 방영 (사과 수요 급증 -> 가격 상승)"
    ]
)

if st.sidebar.button("속보 전파!"):
    if news_event != "선택하세요":
        if "가뭄" in news_event:
            st.session_state.prices['옥수수'] += 3
            st.toast("호외요! 가뭄으로 옥수수 가격이 폭등했습니다!", icon="🔥")
        elif "벌목" in news_event:
            st.session_state.prices['나무'] = max(1, st.session_state.prices['나무'] - 1)
            st.toast("호외요! 벌목 기술 발전으로 나무 가격이 하락했습니다!", icon="🪓")
        elif "원숭이" in news_event:
            st.session_state.prices['바나나'] += 3
            st.toast("호외요! 원숭이 떼의 습격으로 바나나가 귀해졌습니다!", icon="🦍")
        elif "사과" in news_event:
            st.session_state.prices['사과'] += 2
            st.toast("호외요! 사과의 엄청난 효능이 알려져 수요가 폭발합니다!", icon="🍎")
        
        st.session_state.news_history.append(news_event.split("(")[0])
        st.sidebar.success("시장에 뉴스가 반영되었습니다.")


# --- 각 페이즈별 화면 로직 ---

if phase_selection == "1~2. 자원/미션 배분":
    st.title("1~2단계: 자원 및 미션 배분")
    st.write("모든 조에게 랜덤으로 자원이 배분되었으며, 조별 비밀 미션 카드가 지급되었습니다.")
    display_inventory()
    
    with st.expander("조별 미션 확인 (선생님 전용)"):
        for g, m in st.session_state.missions.items():
            st.write(f"**{g}**: {m}")

elif phase_selection == "3. 자유 물물교환":
    st.title("3단계: 자유 물물교환")
    st.write("기준 가격이 없는 상태에서 조끼리 자유롭게 거래를 진행합니다. (미션 아이템 교환 불가)")
    
    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.subheader("조간 물품 이동 처리")
        from_group = st.selectbox("주는 조", list(st.session_state.groups.keys()))
        to_group = st.selectbox("받는 조", list(st.session_state.groups.keys()))
        trade_item = st.selectbox("교환할 물건", ['돌', '나무', '뗀석기', '옥수수', '사과', '바나나'])
        amount = st.number_input("수량", min_value=1, value=1)
        
        if st.button("거래 승인"):
            if st.session_state.groups[from_group][trade_item] >= amount:
                st.session_state.groups[from_group][trade_item] -= amount
                st.session_state.groups[to_group][trade_item] += amount
                st.success(f"거래 완료: {from_group} -> {to_group} ({trade_item} {amount}개)")
            else:
                st.error("자원이 부족합니다.")
    with col2:
        display_inventory()

elif phase_selection == "4. 정보의 공개 (레몬 시장)":
    st.title("4단계: 가치 공개 및 가격표")
    
    if st.session_state.news_history:
        st.warning(f"**최근 주요 뉴스:** {', '.join(st.session_state.news_history)}")
        
    st.subheader("현재 기준 가격표 (가치 척도)")
    price_df = pd.DataFrame(list(st.session_state.prices.items()), columns=['품목', '현재 기준 가치'])
    st.table(price_df)
    
    display_inventory()

elif phase_selection == "5. 화폐 도입 및 중앙 시장":
    st.title("5단계: 화폐의 탄생과 중앙 시장")
    
    if st.button("모든 조에 기초 화폐 10 코인 지급 (1회)"):
        for group in st.session_state.groups:
            st.session_state.groups[group]['돈'] += 10
        st.success("화폐가 일괄 지급되었습니다!")
        
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.subheader("시장 거래소")
        st.write("규칙: 구매 시 기준가의 **+10%**, 판매 시 **-10%**")
        action = st.radio("거래 종류", ["구매하기", "판매하기"], horizontal=True)
        target_group = st.selectbox("거래할 조", list(st.session_state.groups.keys()))
        market_item = st.selectbox("시장 품목", list(st.session_state.market.keys()))
        
        base_price = st.session_state.prices[market_item]
        buy_price = int(base_price * 1.1)
        sell_price = int(base_price * 0.9)
        
        if action == "구매하기":
            st.write(f"**구매가:** {buy_price} 코인 (남은 수량: {st.session_state.market[market_item]}개)")
            if st.button("구매 확정"):
                if st.session_state.groups[target_group]['돈'] >= buy_price and st.session_state.market[market_item] > 0:
                    st.session_state.groups[target_group]['돈'] -= buy_price
                    st.session_state.groups[target_group][market_item] += 1
                    st.session_state.market[market_item] -= 1
                    st.success("구매 완료!")
                else:
                    st.error("돈이 부족하거나 품절되었습니다.")
        else:
            st.write(f"**판매가:** {sell_price} 코인")
            if st.button("판매 확정"):
                if st.session_state.groups[target_group][market_item] > 0:
                    st.session_state.groups[target_group]['돈'] += sell_price
                    st.session_state.groups[target_group][market_item] -= 1
                    st.session_state.market[market_item] += 1
                    st.success("판매 완료!")
                else:
                    st.error("해당 아이템이 없습니다.")
                    
    with col2:
        display_inventory()

elif phase_selection == "6. 경매 시스템":
    st.title("6단계: 다이나믹 경매장")
    st.write("중앙 시장에서 품절되었거나 구할 수 없는 희귀 물품을 경매로 판매합니다.")
    
    st.subheader("경매 낙찰 처리")
    auction_item = st.selectbox("경매 물품", ['바나나', '사과', '옥수수', '뗀석기'])
    auction_amount = st.number_input("경매 수량", min_value=1, value=1)
    
    win_group = st.selectbox("낙찰된 조", list(st.session_state.groups.keys()))
    win_price = st.number_input("최종 낙찰가 (코인)", min_value=1, value=5)
    
    if st.button("낙찰 확정!"):
        if st.session_state.groups[win_group]['돈'] >= win_price:
            st.session_state.groups[win_group]['돈'] -= win_price
            st.session_state.groups[win_group][auction_item] += auction_amount
            st.success(f"{win_group}에 낙찰되었습니다!")
        else:
            st.error("해당 조의 돈이 부족합니다. (대출을 이용하세요!)")
            
    display_inventory()

elif phase_selection == "7. 결과 및 자산 평가":
    st.title("7단계: 최종 결과 및 자산 평가")
    
    st.subheader("1. 조별 미션 달성 여부 확인")
    for group, mission in st.session_state.missions.items():
        st.write(f"- **{group} 미션:** {mission}")
    
    st.divider()
    
    st.subheader("2. 최종 자본주의 승자 (자산 가치 평가)")
    st.write("최종 자산 = 보유 현금 + (보유 아이템 수량 × 현재 기준가) - 대출 상환액(원금+이자 5%)")
    
    final_assets = {}
    for group, data in st.session_state.groups.items():
        item_value = sum(data[item] * st.session_state.prices.get(item, 0) for item in ['돌', '나무', '뗀석기', '옥수수', '사과', '바나나'])
        cash = data['돈']
        loan_repayment = data['대출원금'] * 1.05  # 이자 5% 적용
        total_asset = cash + item_value - loan_repayment
        
        final_assets[group] = {
            '아이템 환산 가치': item_value,
            '보유 현금': cash,
            '상환해야 할 대출금(원금+이자)': round(loan_repayment, 1),
            '최종 순자산': round(total_asset, 1)
        }
    
    asset_df = pd.DataFrame(final_assets).T
    st.dataframe(asset_df.style.highlight_max(subset=['최종 순자산'], color='lightgreen'))
    
    st.balloons()
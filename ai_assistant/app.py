import streamlit as st
import pandas as pd
import plotly.express as px
from ai_assistant import ask_ai
from query_engine import master_data

st.set_page_config(page_title='Automotive Market Intelligence',page_icon='🚗',layout='wide')
st.title('Automotive Market Intelligence')
st.caption('VAHAN • PostgreSQL • Hybrid AI | January 2023 – November 2026')
for key,default in [('messages',[]),('context',None),('cache',{})]:
    if key not in st.session_state: st.session_state[key]=default
with st.sidebar:
    st.header('Market assistant')
    st.write('Local SQL first • Gemini fallback')
    st.caption('2026 is a partial year (Jan–Nov).')
    if st.button('Clear conversation and cache'):
        st.session_state.messages=[]; st.session_state.context=None; st.session_state.cache={}; st.rerun()
    if st.button('Refresh database cache'):
        master_data.cache_clear(); st.session_state.cache={}; st.rerun()
    st.markdown('**Try asking**\n\n- Show top 5 manufacturers in 2026\n- Show monthly EV registrations in 2026\n- What is the EV market share?\n- Compare HERO and HONDA growth in 2026\n- What about 2025?')

def render(m,i):
    if 'error' in m: st.error(m['error']); return
    st.markdown(m['insights'])
    a,b,c=st.columns(3); a.metric('Response time',f"{m['seconds']:.2f}s"); b.metric('API calls',m['calls']); c.metric('Engine', 'Cache' if m['cached'] else m['mode'])
    nlp=m.get('nlp',{})
    if nlp.get('corrections'):
        st.caption('Spelling corrections: '+', '.join(f'{k} → {v}' for k,v in nlp['corrections'].items()))
    if nlp.get('normalized_question') and nlp['normalized_question'] != nlp.get('original_question','').upper().strip().rstrip('?!.,'):
        st.caption('Understood question: '+nlp['normalized_question'])
    for note in nlp.get('disclaimers',[]): st.info(note)
    if m.get('clarification'): return
    df=m['result']; st.dataframe(df,hide_index=True,width='stretch')
    if len(df)>1:
        dates=[x for x in ['period_start','month_start'] if x in df]
        metrics=[x for x in ['yoy_growth_pct','mom_growth_pct','market_share_pct','total_registrations','current_registrations'] if x in df]
        cats=[x for x in ['manufacturer','fuel_type'] if x in df]
        if dates and metrics:
            chart=df.copy(); chart[dates[0]]=pd.to_datetime(chart[dates[0]])
            st.plotly_chart(px.line(chart.sort_values(dates[0]),x=dates[0],y=metrics[0],markers=True),key=f'chart{i}',width='stretch')
        elif cats and metrics and len(df)<=100:
            st.plotly_chart(px.bar(df,x=cats[0],y=metrics[0]),key=f'chart{i}',width='stretch')
    st.download_button('Download CSV',df.to_csv(index=False).encode('utf-8'),file_name='automotive_analysis.csv',mime='text/csv',key=f'csv{i}')
    with st.expander('SQL and parameters'):
        st.code(m['sql'],language='sql'); st.json(m['params'])
for i,m in enumerate(st.session_state.messages):
    with st.chat_message(m['role']):
        if m['role']=='user': st.write(m['content'])
        else: render(m,i)
if question:=st.chat_input('Ask about the automotive market'):
    history='\n'.join(('User: '+m['content']) if m['role']=='user' else ('Assistant: '+m.get('insights','')+'\nSQL: '+m.get('sql','')+'\nParameters: '+str(m.get('params',{}))) for m in st.session_state.messages[-10:])
    st.session_state.messages.append(dict(role='user',content=question))
    with st.chat_message('user'): st.write(question)
    with st.chat_message('assistant'):
        with st.spinner('Analysing market data...'):
            try:
                m=ask_ai(question,history,st.session_state.context,st.session_state.cache)
                st.session_state.context=m['state']
            except Exception as e:
                print("Assistant error:", type(e).__name__, str(e))

                import traceback
                traceback.print_exc()
                st.session_state.context=None
                m=dict(error='Query could not be completed. Check database connectivity, API availability or rephrase the question.')
            m['role']='assistant'; st.session_state.messages.append(m); render(m,len(st.session_state.messages)-1)

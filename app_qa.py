import time
from rag import RagService
import streamlit as st
import config_data as config

# 标题
st.title("智能客服")
st.divider()            # 分隔符,有了标题之后，分隔符下面就是

if "message" not in st.session_state:
    st.session_state["message"] = [{"role": "assistant", "content": "你好，有什么可以帮助你？"}]
# 频繁创建程序就会变卡，创建一次就够了，这样就可以维护好一个rag的实例对象了
if "rag" not in st.session_state:
    st.session_state["rag"] = RagService()
# 把内容全部都显示出来
for message in st.session_state["message"]:
    st.chat_message(message["role"]).write(message["content"])

# 在页面最下方提供用户输入栏
prompt = st.chat_input()

if prompt:

    # 在页面输出用户的提问
    st.chat_message("user").write(prompt)
    # 问题加到历史记录
    st.session_state["message"].append({"role": "user", "content": prompt})

    ai_res_list = []
    with st.spinner("AI思考中..."):
        res_stream = st.session_state["rag"].chain.stream({"input": prompt}, config.session_config)
        # yield

        def capture(generator, cache_list):
        #原样不动的进来，原样不动的出去，在这个过程中往cache_list.append添加了，中间的数据被转到cache_list里面了
            for chunk in generator:
                cache_list.append(chunk)
                yield chunk
        # 流迭代器把内容是输出了。流里面其实已经空了，也拿不到内容了，怎么存历史记录呢？
        st.chat_message("assistant").write_stream(capture(res_stream, ai_res_list))
        st.session_state["message"].append({"role": "assistant", "content": "".join(ai_res_list)})

# ["a", "b", "c"]   "".join(list)    -> abc
# ["a", "b", "c"]   ",".join(list)    -> a,b,c
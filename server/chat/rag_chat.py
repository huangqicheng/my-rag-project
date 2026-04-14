# 文件路径: server/chat/rag_chat.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import asyncio
from fastapi import Body, HTTPException
from typing import List, Union, Optional
from sse_starlette.sse import EventSourceResponse
from configs.model_config import LLM_MODELS, TEMPERATURE
from server.utils import wrap_done
from server.chat.utils import History
from typing import AsyncIterable
import json
from langchain.callbacks import AsyncIteratorCallbackHandler
import uuid
from fastapi import Body, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from server.db.session import get_async_db
from server.db.repository.message_repository import add_message_to_db
from server.callback_handler.conversation_callback_handler import ConversationCallbackHandler
from server.verify.check_user import check_user

# LlamaIndex相关导入
from configs.kb_config import KB_ROOT_PATH, EMBEDDING_MODEL_NAME
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core import Settings

async def rag_chat(query: str = Body(..., description="用户输入", examples=["你好"]),
                   user_id: str = Body("", description="用户ID"),
                   conversation_id: str = Body("", description="对话框ID"),
                   conversation_name: str = Body("", description="对话框名称"),
                   history_len: int = Body(-1, description="从数据库中取历史消息的数量"),
                   history: Union[int, List[History]] = Body([],
                                                             description="历史对话，设为一个整数可以从数据库中读取历史消息",
                                                             examples=[[{"role": "user",
                                                                         "content": "我们来玩成语接龙，我先来，生龙活虎"},
                                                                        {"role": "assistant", "content": "虎头虎脑"}]]
                                                             ),
                   stream: bool = Body(False, description="流式输出"),
                   model_name: str = Body(LLM_MODELS[0], description="LLM 模型名称。"),
                   temperature: float = Body(TEMPERATURE, description="LLM 采样温度", ge=0.0, le=2.0),
                   max_tokens: Optional[int] = Body(None, description="限制LLM生成Token数量，默认None代表模型最大值"),
                   kb_name: str = Body(..., description="知识库名称"),
                   ):
    """
    基于LlamaIndex的RAG对话接口
    :param query: 在对话框输入的问题
    :param user_id: 用户的id（经过登录校验的）
    :param conversation_id: 对话框的id
    :param conversation_name: 对话框的名称
    :param history_len: 从数据库中查询历史消息的数量
    :param history: 历史对话
    :param stream: 是否流式输出
    :param model_name: 大模型的名称
    :param temperature: 大模型的采样温度
    :param max_tokens: 大模型的最大输入限制
    :param kb_name: 知识库名称
    :return:
    """

    async def chat_iterator() -> AsyncIterable[str]:
        callback = AsyncIteratorCallbackHandler()
        callbacks = [callback]

        # 进行用户校验
        await check_user(user_id)

        # 构造一个新的Message_ID记录
        message_id = await add_message_to_db(user_id=user_id,
                                             conversation_id=conversation_id,
                                             conversation_name=conversation_name,
                                             prompt_name="rag_chat",
                                             query=query
                                             )

        conversation_callback = ConversationCallbackHandler(conversation_id=conversation_id,
                                                            message_id=message_id,
                                                            chat_type="rag_chat",
                                                            query=query)
        callbacks.append(conversation_callback)

        # 检查知识库是否存在
        kb_path = os.path.join(KB_ROOT_PATH, kb_name)
        if not os.path.exists(kb_path):
            raise HTTPException(status_code=404, detail=f"知识库 {kb_name} 不存在")

        # 初始化LlamaIndex设置
        Settings.embed_model = HuggingFaceEmbedding(model_name=EMBEDDING_MODEL_NAME)
        Settings.node_parser = SentenceSplitter(chunk_size=512, chunk_overlap=50)
        Settings.num_output = 512

        # 加载知识库文档
        documents = SimpleDirectoryReader(kb_path).load_data()
        
        # 创建索引
        index = VectorStoreIndex.from_documents(documents)
        
        # 创建查询引擎
        query_engine = index.as_query_engine(streaming=stream)
        
        # 执行查询
        response = query_engine.query(query)
        
        if stream:
            # 流式输出
            async def response_generator():
                for token in response.response_gen:
                    yield json.dumps(
                        {"text": token, "message_id": message_id},
                        ensure_ascii=False)
            
            async for item in response_generator():
                yield item
        else:
            # 非流式输出
            yield json.dumps(
                {"text": str(response), "message_id": message_id},
                ensure_ascii=False)

    return EventSourceResponse(chat_iterator())
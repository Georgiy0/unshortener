import logging

from ..entity import *

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, ApplicationBuilder, ContextTypes, filters,\
    TypeHandler, MessageHandler, ConversationHandler, CommandHandler, ApplicationHandlerStop

from ..config import BotConfig
from datetime import datetime

from enum import IntEnum
from urllib.parse import urlparse

from ..data import make_sql_data

from typing import Dict

import re

from io import BytesIO, StringIO
import csv

logging.basicConfig(
    format='%(asctime)s %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def uri_validator(url) -> bool:
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except AttributeError:
        return False

class AddLinkStates(IntEnum):
    cSetUrl = 1
    cSetName = 2
    cSetShortPath = 3


class AdminBot:
    cUserIdKey = "user_id"
    cLinkDataKey = "link_data"

    cAddLinkCommand = "add"
    cCancelCommand = "cancel"
    cGetLinksCommand = "links"
    cGetHitsCommand = "hits"

    cHelpMessage = """/add - add link
/cancel - cancel current operation
/links - get registered links
/hits - get links' hit stats"""

    cLinksCsvId = "id"
    cLinksCsvName = "name"
    cLinksCsvUrl = "url"
    cLinksCsvShortPath = "short_path"

    cLinksCsvHeader = [
        cLinksCsvId,
        cLinksCsvName,
        cLinksCsvUrl,
        cLinksCsvShortPath
    ]

    cHitsCsvId = "id"
    cHitsCsvLinkId = "link_id"
    cHitsCsvTimestamp = "timestamp"
    cHitsCsvIp = "ip"

    cHitsCsvHeader = [
        cHitsCsvId,
        cHitsCsvLinkId,
        cHitsCsvTimestamp,
        cHitsCsvIp
    ]

    cShortPathPattern = re.compile(r"^[\w0-9\-\_]+$")

    def __init__(self, botconfig: BotConfig) -> None:
        self.__config = botconfig

        self.__token = botconfig.token
        self.__unshortener_url = botconfig.unshortener_url
        self.__app = Application = None
        self.__data = make_sql_data(botconfig.conn_config.sqlconn)

    def initdb(self) -> None:
        self.__data.initdb()

    async def __auth_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = update.effective_chat.id
        user = self.__data.get_user(chat_id)
        if user is not None:
            context.user_data[AdminBot.cUserIdKey] = user.id
            return
        
        regcode = update.message.text
        name = self.__data.use_regcode(regcode)
        if name is not None:
            self.__data.add_user(chat_id, name)
            await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Hi, {name}!")
        else:
            await context.bot.send_message(chat_id=update.effective_chat.id, text="Use registration code...")
            raise ApplicationHandlerStop
        
    async def __add_link_conversation_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data[AdminBot.cLinkDataKey] = Link(id=0, user_id=context.user_data[AdminBot.cUserIdKey], url="", short_path="", name="")
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Enter URL")
        return AddLinkStates.cSetUrl
    
    async def __add_link_conversation_set_url(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        url = update.message.text
        if not uri_validator(url):
            await context.bot.send_message(chat_id=update.effective_chat.id, text="Invalid URL. Enter valid URL.")
            return AddLinkStates.cSetUrl
        
        link: Link = context.user_data[AdminBot.cLinkDataKey]
        link.url = url
        context.user_data[AdminBot.cLinkDataKey] = link

        await context.bot.send_message(chat_id=update.effective_chat.id, text="Enter link name.")
        return AddLinkStates.cSetName
    
    async def __add_link_conversation_set_name(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        name = update.message.text
        existing = self.__data.get_link_by_name(name)
        if existing is not None:
            await context.bot.send_message(chat_id=update.effective_chat.id, text="This name was already used. Select another name.")
            return AddLinkStates.cSetName
        
        link: Link = context.user_data[AdminBot.cLinkDataKey]
        link.name = name
        context.user_data[AdminBot.cLinkDataKey] = link

        await context.bot.send_message(chat_id=update.effective_chat.id, text="Enter link short path")
        return AddLinkStates.cSetShortPath
    
    async def __add_link_conversation_set_short_path(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        short_path = update.message.text

        if not AdminBot.cShortPathPattern.match(short_path):
            await context.bot.send_message(chat_id=update.effective_chat.id, text="Invalid short path (short path should comply to regex: \"^[\w0-9\-\_]+$\"). Enter valid short path.")
            return AddLinkStates.cSetShortPath

        existing = self.__data.get_link_by_short_path(short_path)
        if existing is not None:
            await context.bot.send_message(chat_id=update.effective_chat.id, text="This short path was already used. Select another short path.")
            return AddLinkStates.cSetShortPath
        
        link: Link = context.user_data[AdminBot.cLinkDataKey]
        link.short_path = short_path

        logging.log(logging.INFO, f"ADDING LINK: {link}")
        
        self.__data.add_link(link)
        context.user_data[AdminBot.cLinkDataKey] = None

        await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Added link: {self.__unshortener_url}{link.short_path}")
        return ConversationHandler.END
    
    async def __help_hanlder(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await context.bot.send_message(chat_id=update.effective_chat.id, text=AdminBot.cHelpMessage)

    async def __cancel_conversation(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await context.bot.send_message(chat_id=update.effective_chat.id, text=AdminBot.cHelpMessage)
        return ConversationHandler.END
    
    def __link_to_csv_row(self, link: Link) -> Dict[str,str]:
        return {
            AdminBot.cLinksCsvId: str(link.id),
            AdminBot.cLinksCsvName: link.name,
            AdminBot.cLinksCsvUrl: link.url,
            AdminBot.cLinksCsvShortPath: link.short_path
        }
    
    async def __get_links_command_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        links = self.__data.get_links()

        with StringIO() as fs:
            writer = csv.DictWriter(fs, fieldnames=AdminBot.cLinksCsvHeader)
            writer.writeheader()
            writer.writerows(map(lambda l: self.__link_to_csv_row(l), links))

            fs.flush()
            bytesio = BytesIO(fs.getvalue().encode(f"utf-8"))
            
            filename = f"links.csv"
            caption = f"Exported {len(links)} links."

            await context.bot.send_document(chat_id=update.effective_chat.id, document=bytesio, filename=filename, caption=caption)

    def __hit_to_csv_row(self, hit: Hit) -> Dict[str,str]:
        return {
            AdminBot.cHitsCsvId: str(hit.id),
            AdminBot.cHitsCsvLinkId: str(hit.link_id),
            AdminBot.cHitsCsvTimestamp: hit.timestamp.strftime("%d.%m.%Y %H:%M"),
            AdminBot.cHitsCsvIp: hit.ip
        }

    async def __get_hits_command_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        hits = self.__data.get_hits()

        with StringIO() as fs:
            writer = csv.DictWriter(fs, fieldnames=AdminBot.cHitsCsvHeader)
            writer.writeheader()
            writer.writerows(map(lambda h: self.__hit_to_csv_row(h), hits))

            fs.flush()
            bytesio = BytesIO(fs.getvalue().encode(f"utf-8"))
            
            filename = f"hits.csv"
            caption = f"Exported {len(hits)} link hits."

            await context.bot.send_document(chat_id=update.effective_chat.id, document=bytesio, filename=filename, caption=caption)

    def build(self) -> None:
        self.initdb()
        
        self.__app = ApplicationBuilder().token(self.__token).build()
        self.__app.add_handler(TypeHandler(Update, self.__auth_handler), -1)

        add_link_conversation = ConversationHandler(
            entry_points=[CommandHandler(AdminBot.cAddLinkCommand, self.__add_link_conversation_start)],
            states={
                AddLinkStates.cSetUrl: [MessageHandler(filters.Regex(r".*"), self.__add_link_conversation_set_url)],
                AddLinkStates.cSetName: [MessageHandler(filters.Regex(r".*"), self.__add_link_conversation_set_name)],
                AddLinkStates.cSetShortPath: [MessageHandler(filters.Regex(r".*"), self.__add_link_conversation_set_short_path)],
            },
            fallbacks=[CommandHandler(AdminBot.cCancelCommand, self.__cancel_conversation)]
        )
        self.__app.add_handler(add_link_conversation)

        self.__app.add_handler(CommandHandler(AdminBot.cGetLinksCommand, self.__get_links_command_handler))
        self.__app.add_handler(CommandHandler(AdminBot.cGetHitsCommand, self.__get_hits_command_handler))

        self.__app.add_handler(MessageHandler(None, self.__help_hanlder))


    def run(self) -> None:
        self.__app.run_polling()

    def add_reg_code(self, code: str, alias: str) -> None:
        self.__data.add_regcode(code, alias)


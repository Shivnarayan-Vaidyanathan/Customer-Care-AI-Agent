# import json
# from azure.data.tables import TableServiceClient, UpdateMode
# from core.config import settings
# from core.interfaces import IHistoryStore

# class AzureTableHistoryStore(IHistoryStore):
#     """
#     Maintains the exact previous logic for saving ticket history,
#     isolated so it can be swapped out if required.
#     """
#     def __init__(self):
#         self.table_client_service = TableServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)
#         self.table_name = settings.HISTORY_TABLE_NAME
#         self._ensure_table()

#     def _ensure_table(self):
#         try:
#             self.table_client_service.create_table_if_not_exists(table_name=self.table_name)
#         except Exception as e:
#             print(f"Error ensuring table: {e}")

#     def save_ticket(self, ticketid: str, prompt: str, response: str, searchOutput: list, feedback: str = ""):
#         table_client = self.table_client_service.get_table_client(table_name=self.table_name)
#         search_output_str = json.dumps([item.dict() if hasattr(item, "dict") else item for item in searchOutput])
        
#         entity = {
#             "PartitionKey": "TicketData",
#             "RowKey": ticketid, 
#             "ticketid": ticketid,
#             "prompt": prompt,
#             "response": response,
#             "searchOutput": search_output_str,
#             "feedback": feedback
#         }
#         table_client.upsert_entity(mode=UpdateMode.REPLACE, entity=entity)

#     def get_all_tickets(self) -> list:
#         return self.search_tickets(None, None)

#     def search_tickets(self, ticketid: str = None, keyword: str = None) -> list:
#         table_client = self.table_client_service.get_table_client(table_name=self.table_name)
#         history = []
        
#         try:
#             entities = list(table_client.query_entities(query_filter=""))
#             try:
#                 entities.sort(key=lambda x: getattr(x, 'metadata', {}).get('timestamp') or x.get('Timestamp', ''), reverse=True)
#             except Exception:
#                 entities.reverse()

#             if ticketid and ticketid.strip():
#                 filtered_entities = [e for e in entities if e.get("ticketid") == ticketid.strip()]
#             elif keyword and keyword.strip():
#                 kw = keyword.lower().strip()
#                 filtered_entities = [e for e in entities if kw in e.get("prompt", "").lower()]
#             else:
#                 filtered_entities = entities[:5]

#             for entity in filtered_entities:
#                 raw_search_output = entity.get("searchOutput", "[]")
#                 try:
#                     parsed_search_output = json.loads(raw_search_output)
#                 except:
#                     parsed_search_output = []

#                 history.append({
#                     "ticketid": entity.get("ticketid", ""),
#                     "prompt": entity.get("prompt", ""),
#                     "response": entity.get("response", ""),
#                     "searchOutput": parsed_search_output,
#                     "feedback": entity.get("feedback", "")
#                 })
#         except Exception as e:
#             print(f"Error searching table: {e}")
            
#         return history

#     def update_feedback(self, ai_response: str, feedback: str) -> bool:
#         table_client = self.table_client_service.get_table_client(table_name=self.table_name)
#         try:
#             entities = table_client.query_entities(query_filter="")
#             for entity in entities:
#                 if entity.get("response") == ai_response:
#                     entity["feedback"] = feedback
#                     table_client.update_entity(mode=UpdateMode.REPLACE, entity=entity)
#                     return True
#             return False
#         except Exception as e:
#             print(f"Error updating feedback: {e}")
#             return False




import json
from azure.data.tables import TableServiceClient, UpdateMode
from core.config import settings
from core.interfaces import IHistoryStore

class AzureTableHistoryStore(IHistoryStore):
    def __init__(self):
        self.table_client_service = TableServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)
        self.table_name = settings.HISTORY_TABLE_NAME
        self._ensure_table()

    def _ensure_table(self):
        try:
            self.table_client_service.create_table_if_not_exists(table_name=self.table_name)
        except Exception as e:
            print(f"[ERROR] Could not verify/create Azure Table: {e}")

    def save_ticket(self, ticketid: str, prompt: str, response: str, searchOutput: list, feedback: str = ""):
        try:
            table_client = self.table_client_service.get_table_client(table_name=self.table_name)
            
            # Bulletproof Serialization (Handles old & new Pydantic models cleanly)
            safe_output = []
            for item in searchOutput:
                if hasattr(item, "model_dump"):
                    safe_output.append(item.model_dump())
                elif hasattr(item, "dict"):
                    safe_output.append(item.dict())
                else:
                    safe_output.append(vars(item) if hasattr(item, "__dict__") else str(item))
                    
            search_output_str = json.dumps(safe_output)
            
            entity = {
                "PartitionKey": "TicketData",
                "RowKey": str(ticketid), 
                "ticketid": str(ticketid),
                "prompt": str(prompt),
                "response": str(response),
                "searchOutput": search_output_str,
                "feedback": str(feedback)
            }
            table_client.upsert_entity(mode=UpdateMode.REPLACE, entity=entity)
            
        except Exception as e:
            # We catch the error so it DOES NOT crash the Mistral Response!
            print(f"[ERROR] Failed to save ticket to Azure Table: {e}")

    def get_all_tickets(self) -> list:
        return self.search_tickets(None, None)

    def search_tickets(self, ticketid: str = None, keyword: str = None) -> list:
        table_client = self.table_client_service.get_table_client(table_name=self.table_name)
        history = []
        
        try:
            entities = list(table_client.query_entities(query_filter=""))
            try:
                entities.sort(key=lambda x: getattr(x, 'metadata', {}).get('timestamp') or x.get('Timestamp', ''), reverse=True)
            except Exception:
                entities.reverse()

            if ticketid and ticketid.strip():
                filtered_entities = [e for e in entities if e.get("ticketid") == ticketid.strip()]
            elif keyword and keyword.strip():
                kw = keyword.lower().strip()
                filtered_entities = [e for e in entities if kw in e.get("prompt", "").lower()]
            else:
                filtered_entities = entities[:5]

            for entity in filtered_entities:
                raw_search_output = entity.get("searchOutput", "[]")
                try:
                    parsed_search_output = json.loads(raw_search_output)
                except:
                    parsed_search_output = []

                history.append({
                    "ticketid": entity.get("ticketid", ""),
                    "prompt": entity.get("prompt", ""),
                    "response": entity.get("response", ""),
                    "searchOutput": parsed_search_output,
                    "feedback": entity.get("feedback", "")
                })
        except Exception as e:
            print(f"Error searching table: {e}")
            
        return history

    def update_feedback(self, ai_response: str, feedback: str) -> bool:
        table_client = self.table_client_service.get_table_client(table_name=self.table_name)
        try:
            entities = table_client.query_entities(query_filter="")
            for entity in entities:
                if entity.get("response") == ai_response:
                    entity["feedback"] = feedback
                    table_client.update_entity(mode=UpdateMode.REPLACE, entity=entity)
                    return True
            return False
        except Exception as e:
            print(f"Error updating feedback: {e}")
            return False
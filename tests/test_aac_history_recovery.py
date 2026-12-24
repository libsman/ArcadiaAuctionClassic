import unittest
from pathlib import Path
from lupa.lua51 import LuaRuntime
LUA=Path(__file__).resolve().parents[1]/"addon/ArcadiaAuctionClassic/Lua"
class HistoryRecoveryTests(unittest.TestCase):
 def setUp(self):
  self.l=LuaRuntime()
  self.l.execute("""
  now=0;open=true;closing=false;sent={};saved={};shown={};notices={};links={}
  GetTime=function() return now end
  AAC={Events={},CanRequest=function() return open end,Market={
   IsClosing=function() return closing end,Feature=function() return true end,
   Active=function() return false end,Notice=function(s) table.insert(notices,s) end}}
  AuctionItemHistoryRequestByID=function(id) table.insert(sent,id) end
  GetAuctionHistoryItemNums=function() return #links end
  GetAuctionHistoryItemLink=function(i) return links[i] end
  """)
  self.l.execute((LUA/'aac_history.lua').read_text(encoding='utf-8-sig'))
  self.l.execute("""H=AAC.History
  H.Queue_AddHistory=function(id) table.insert(saved,id) end
  H.List_Show=function() table.insert(shown,H.curItem) end
  function ask(id) H.RequestHistoryPopup(0,id);H.Tick(now) end
  function reply(id) links={string.format('|Hitem:%x 0|h[Item]|h',id)};AAC.Events.AUCTION_HISTORY_SHOW() end
  """)
 def test_background_history_is_only_queued_for_bargains(self):
  for filename in ("aac_browse.lua", "aac_dashboard.lua"):
   self.assertNotIn("History.Queue_Insertitem", (LUA/filename).read_text(encoding="utf-8-sig"))
  filters=(LUA/"aac_filters.lua").read_text(encoding="utf-8-sig")
  self.l.execute("Filters={}\n"+filters[filters.index("function Filters.Bargain"):filters.index("Filters.Register({coms = AAC_COMMAND_BARGAIN")])
  self.l.execute("""H.GetAveragePrice=function() return nil end
  local row={itemid=1001,link='link',auctionid=1}
  Filters.Bargain({},row); Filters.Bargain({},row)
  H.Tick(0); assert(#sent==1 and sent[1]==1001 and #H.PriceHistoryQueue==0)""")
 def test_timeout_retries_once_then_releases(self):
  self.l.execute("""ask(1001);now=5;H.Tick(now);assert(#sent==2)
  now=10;H.Tick(now);assert(not H.RequestPending and #notices==1)
  ask(1002);reply(1002);assert(shown[1]==1002)""")
 def test_late_foreign_or_mixed_rows_leave_current_request_pending(self):
  self.l.execute("""ask(1001);now=4;ask(1002);now=5;H.Tick(now)
  assert(sent[2]==1002);reply(1001);assert(#saved==0 and H.RequestPending.itemid==1002)
  links={'|Hitem:3ea|h[B]|h','|Hitem:3e9|h[A]|h'};AAC.Events.AUCTION_HISTORY_SHOW()
  assert(#saved==0 and H.RequestPending.itemid==1002)
  reply(1002);assert(saved[1]==1002 and shown[1]==1002)""")
 def test_close_without_reply_recovers_without_resending(self):
  self.l.execute("""ask(1001);H.PrepareClose();open=false;now=6;H.Tick(now)
  assert(not H.RequestPending and #sent==1 and #notices==0)
  open=true;ask(1002);reply(1001);reply(1002);assert(shown[1]==1002)""")
 def test_empty_and_unreadable_replies_never_publish_prices(self):
  self.l.execute("""ask(1001);links={'garbage'};AAC.Events.AUCTION_HISTORY_SHOW()
  assert(H.RequestPending and #saved==0)
  links={};AAC.Events.AUCTION_HISTORY_HIDE();assert(not H.RequestPending and #saved==0)
  now=2;ask(1002);reply(1002);assert(shown[1]==1002)""")
 def test_background_timeout_is_silent_and_continues(self):
  self.l.execute("""H.Queue_Insertitem(0,'A','link',1001);H.Queue_Insertitem(0,'B','link',1002)
  H.Tick(0);now=5;H.Tick(now);assert(sent[2]==1002 and #notices==0)
  reply(1002);assert(saved[1]==1002)""")
 def test_browse_specific_history_checks_original_link_before_request(self):
  self.l.execute("""local link='|Hitem:3e9 0|h[A]|h'
  GetAuctionBrowseItemLink=function() return link end
  AuctionBrowseHistoryRequest=function(index,stats) assert(index==7 and stats);specific=true end
  H.RequestHistoryPopup(7,1001,nil,false,link);H.Tick(now);assert(specific and #sent==0)
  AAC.Events.AUCTION_HISTORY_HIDE();now=2;specific=false
  H.RequestHistoryPopup(7,1001,nil,false,link);link='|Hitem:3ea|h[B]|h';H.Tick(now)
  assert(not specific and sent[1]==1001)""")
 def test_sell_specific_history_does_not_follow_changed_slot_on_retry(self):
  self.l.execute("""AAC.Sell={};slot='|Hitem:3e9|h[A]|h'
  GetAuctionItemLink=function() return slot end
  AuctionItemHistoryRequest=function() specific=(specific or 0)+1 end
  H.RequestHistoryPopup(nil,1001,nil,true);H.Tick(now);assert(specific==1)
  slot='|Hitem:3ea|h[B]|h';now=5;H.Tick(now)
  assert(specific==1 and sent[1]==1001)""")
 def test_same_base_id_different_stat_reply_is_rejected(self):
  self.l.execute("""local a='|Hitem:3e9 0 abc 123 0 0 0 0 0 0 0 def 3e9|h[Stone]|h'
  local b='|Hitem:3e9 0 abc 456 0 0 0 0 0 0 0 def 3e9|h[Stone]|h'
  GetObjectInfo=function() return 0,1 end
  GetAuctionBrowseItemLink=function() return a end
  AuctionBrowseHistoryRequest=function() end
  H.RequestHistoryPopup(7,1001,nil,false,a);H.Tick(now)
  links={b};AAC.Events.AUCTION_HISTORY_SHOW();assert(H.RequestPending and #saved==0)
  links={a};AAC.Events.AUCTION_HISTORY_SHOW();assert(not H.RequestPending and saved[1]==1001)
  """)
 def test_dirty_stones_are_grouped_without_mixing_clean_or_named_stats(self):
  self.l.execute("""
  local id=202852
  local function stone(words)
   return '|Hitem:31864 1 abc '..words..' 0 0 0 0 0 fce1 31864 '..string.rep('0',50)..'|h[Stone]|h'
  end
  local clean=stone('0 0 0')
  local named=stone('1001 0 0')
  local partial=stone('10021001 10041003 1005')
  local first=stone('10021001 10041003 10061005')
  local second=stone('10081009 100a100b 100c100d')
  local premium=stone('20022001 20042003 20062005')
  GetObjectInfo=function() return 0,1 end
  GetItemInherent=function(link,i)
    local n=0
    for word in link:gmatch('%S+') do
      n=n+1
      if n==4+math.floor((i-1)/2) then
        local v=tonumber(word,16)
        local attr=(i%2==1 and v or math.floor(v/65536))%65536
        if attr~=0 then return attr+500000 end
        return 0
      end
    end
  end
  GetQualityByGUID=function(id) return id>=500000+0x2000 and 2 or 1 end
  local selected=first
  GetAuctionBrowseItemLink=function() return selected end
  AuctionBrowseHistoryRequest=function() end
  local rows
  H.Queue_AddHistory=function(id,m,total,key)
   rows=m
   AAC_SavedHistoryTable[id]={statKey=key,[5]=705}
  end
  links={clean,partial,second,named,premium}
  H.RequestHistoryPopup(1,id,nil,false,first); H.Tick(0)
  AAC.Events.AUCTION_HISTORY_SHOW()
  assert(not H.RequestPending and #shown==1,'different random stats are still dirty')
  assert(#rows==1 and rows[1].source==3 and rows[1].link==second)
  assert(H.GetAveragePrice(id,first)==705 and H.GetAveragePrice(id,second)==705)
  assert(not H.GetAveragePrice(id,clean) and not H.GetAveragePrice(id,named))
  assert(not H.GetAveragePrice(id,partial) and not H.GetAveragePrice(id,premium))
  links={second,first,named,clean}
  H.RequestHistoryPopup(1,id,nil,false,named);H.Tick(2)
  AAC.Events.AUCTION_HISTORY_SHOW()
  assert(#rows==1 and rows[1].source==3 and #shown==2)
  GetAuctionItemLink=function() return second end
  AuctionItemHistoryRequest=function() end
  H.RequestHistoryPopup(nil,id,nil,true);H.Tick(4)
  AAC.Events.AUCTION_HISTORY_SHOW()
  assert(#rows==2 and #shown==3 and rows[1].source==1 and rows[2].source==2)
  AAC_TOOLS_NO_HISTORY_DATA='no data'
  links={clean,named}
  H.RequestHistoryPopup(1,id,nil,false,first);H.Tick(6)
  AAC.Events.AUCTION_HISTORY_SHOW()
  assert(not H.RequestPending and #shown==3 and #notices==1 and notices[1]:find('no data',1,true))
  H.Tick(16);assert(not H.RequestPending and #notices==1)
  """)
 def test_mixed_t13_rows_filter_before_saving_and_rendering(self):
  self.l.execute((LUA/'aac_history.lua').read_text(encoding='utf-8-sig'))
  self.l.execute("""
  H=AAC.History
  local id=202852
  function stone(stat,n)
    return string.format('|Hitem:31864 1 %x %s 0 0 0 0 0 0 0 fce1 31864 %s|h[Stone]|h',n,stat, string.rep('0',50))
  end
  local clean=stone('0',200)
  local dirty=stone('1234',210)
  for i=1,100 do links[i]=stone(i%6==1 and '1234' or '0',i) end
  GetObjectInfo=function() return 0,1 end
  GetAuctionBrowseItemLink=function() return clean end
  AuctionBrowseHistoryRequest=function() end
  GetQualityByGUID=function() return 3 end
  GetAuctionHistoryItemInfo=function(i)
    return 'Stone',1,3,'icon'..i,'seller','buyer','account',i%6==1 and 700 or 9000+i,2026,12,24,1,1,1
  end
  local function dummy() end
  local frame={SetText=dummy, SetColor=dummy, Show=dummy, Hide=dummy}
  AAC_HistoryHeaderPPU=frame
  AAC_HistoryListScrollBar={SetMinMaxValues=function(_,lo,hi) limit=hi end, Show=dummy, Hide=dummy,
   SetValue=function(_,v) offset=v end, GetValue=function() return offset or 0 end}
  AAC_HistoryList={Show=function() displayed=true end, Hide=dummy, IsVisible=function() return false end}
  AAC.Tools={GetWhiteValue=function() return 1 end, ParseLink=function(l) return 0,'Stone' end, Trim=tostring,
     ChatEdit_AddItemLink=function(l) copied=l end}
  GetItemQualityColor=dummy; SetItemButtonTexture=dummy; SetItemButtonCount=dummy
  MoneyFrame_Update=function(name,v) _G[name]=v end
  IsShiftKeyDown=function() return true end
  for i=1,10 do
   local n='AAC_HistoryListItem'..i
   for _,k in ipairs({'','IconRed','Name','DateText','SellerText','BuyerText','PPU'}) do _G[n..k]=frame end
   _G[n..'Icon']={GetName=function() return n..'Icon' end}
  end
  H.RequestHistoryPopup(5,id,nil,false,clean); H.Tick(0)
  AAC.Events.AUCTION_HISTORY_SHOW()
  assert(not H.RequestPending and displayed and limit==73,'clean rows missing')
  assert(#AAC_SavedHistoryTable[id][3]==83 and #HISTORYDATA_AAC==83)
  assert(H.GetAveragePrice(id,clean)>9000 and not H.GetAveragePrice(id,dirty))
  for _,mode in ipairs({'PRICE_ASC','PRICE_DES'}) do
   AAC_HISTORY_SORTMODE=mode
   AAC_HistorySort_PriceSort={SetFile=dummy}
   AAC_HistorySort_DateSort=AAC_HistorySort_PriceSort
   AAC_HistorySort_SellerSort=AAC_HistorySort_PriceSort
   AAC_HistorySort_BuyerSort=AAC_HistorySort_PriceSort
   H.Sort_OnClick({GetID=function() return 4 end,Sort=AAC_HistorySort_PriceSort})
   for _,n in ipairs({0,73}) do
    offset=n; H.List_UpdateItems()
    for i=1,10 do
     local row='AAC_HistoryListItem'..i
     local button=_G[row..'Icon']
     local source=101-button.index
     assert(source%6~=1 and _G[row..'Price']==9000+source)
     H.List_ItemIcon_OnClick(button,'LBUTTON')
     assert(copied==links[source])
    end
   end
  end
  H.RequestHistoryPopup(7,id,nil,false,dirty); H.Tick(2)
  AAC.Events.AUCTION_HISTORY_SHOW()
  assert(limit==7 and offset==0 and #AAC_SavedHistoryTable[id][3]==17)
  assert(H.GetAveragePrice(id,dirty)==700 and not H.GetAveragePrice(id,clean))
  """)
if __name__=='__main__': unittest.main()

-- Classic 1.3: shared presentation. All trading continues through the existing confirmation paths.
local C={}
AAC.Classic=C
local rows={
EN="Ending soon|Featured offers|More offers|Filters|Upgrade|Market / item|Status|Promote|Extend|Cancel|Searching…|Fee-free today|No commission|Standard fee|Save a search|Select an offer|No offers|Sell an item",
DE="Läuft bald ab|Hervorgehobene Angebote|Weitere Angebote|Filter|Aufwertung|Markt / Stück|Status|Hervorheben|Verlängern|Abbrechen|Suche läuft …|Heute noch provisionsfrei|Keine Provision|Reguläre Provision|Suche speichern|Angebot auswählen|Keine Angebote|Gegenstand verkaufen",
ES="Terminan pronto|Ofertas destacadas|Más ofertas|Filtros|Mejora|Mercado / ud.|Estado|Destacar|Ampliar|Cancelar|Buscando…|Hoy sin comisión|Sin comisión|Comisión normal|Guardar búsqueda|Elegir oferta|Sin ofertas|Vender objeto",
FR="Expire bientôt|Offres en vedette|Autres offres|Filtres|Amélioration|Marché / unité|État|Promouvoir|Prolonger|Annuler|Recherche…|Sans frais aujourd’hui|Sans commission|Commission normale|Enregistrer la recherche|Choisir une offre|Aucune offre|Vendre un objet",
PL="Wkrótce wygasną|Wyróżnione oferty|Więcej ofert|Filtry|Ulepszenie|Rynek / szt.|Stan|Wyróżnij|Przedłuż|Anuluj|Wyszukiwanie…|Dziś bez prowizji|Bez prowizji|Zwykła prowizja|Zapisz wyszukiwanie|Wybierz ofertę|Brak ofert|Sprzedaj przedmiot",
RU="Скоро истекают|Особые предложения|Ещё лоты|Фильтры|Улучшение|Рынок / шт.|Статус|Выделить|Продлить|Отменить|Поиск…|Сегодня без комиссии|Без комиссии|Обычная комиссия|Сохранить поиск|Выбрать лот|Нет лотов|Продать предмет",
TR="Yakında bitecek|Öne çıkanlar|Diğer teklifler|Filtreler|Yükseltme|Pazar / adet|Durum|Öne çıkar|Uzat|İptal|Aranıyor…|Bugün komisyonsuz|Komisyon yok|Normal komisyon|Aramayı kaydet|Teklif seç|Teklif yok|Eşya sat",
JP="まもなく終了|注目の出品|他の出品|フィルター|強化|市場単価|状態|宣伝|延長|取消|検索中…|本日の手数料免除残高|手数料なし|通常の手数料|検索を保存|出品を選択|出品なし|アイテムを売る",
KR="곧 종료|추천 매물|다른 매물|필터|강화|시장 단가|상태|홍보|연장|취소|검색 중…|오늘 수수료 면제 잔액|수수료 없음|일반 수수료|검색 저장|매물 선택|매물 없음|아이템 판매",
CN="即将结束|推荐商品|更多商品|筛选|强化|市场单价|状态|推广|延长|取消|搜索中…|今日剩余免佣额度|免佣金|标准佣金|保存搜索|选择商品|暂无商品|出售物品",
TW="即將結束|推薦商品|更多商品|篩選|強化|市場單價|狀態|推廣|延長|取消|搜尋中…|今日剩餘免佣額度|免佣金|標準佣金|儲存搜尋|選擇商品|暫無商品|出售物品"
}
local t={}
C.t=t
local i=0
local keys={"soon","featured","otherOffers","filters","plus","market","status","promoteShort","extendShort","cancelShort","loading","left","free","regular","save","select","empty","sellItem"}
for value in (rows[AAC.UX.language] or rows.EN):gmatch("[^|]+") do i=i+1;t[keys[i]]=value end
local function native(key) return TEXT("UI_AUCTIONHUB_"..key) end
t.buyers=native("BO_SELLABLE")
t.all=native("BO_ALL_ORDERS")
local function move(w,parent,x,y,width,height)
    w:ClearAllAnchors()
    w:SetAnchor("TOPLEFT","TOPLEFT",parent,x,y)
    if width then w:SetSize(width,height) end
end
function C.Stripe(bg,n)
    if n%2==0 then bg:SetColor(.045,.037,.024);bg:Show() else bg:Hide() end
end
function C.Balance()
    if not GetAuctionLinkedWaiverUsage or not IsFunctionEnable(9109) then return end
    local used,limit=GetAuctionLinkedWaiverUsage()
    if type(used)=="number" and type(limit)=="number" then return math.max(0,limit-used) end
end
function C.Linked(row,remaining)
    if not row.linkedSeller or not IsFunctionEnable(9109) or (row.buyoutPrice or 0)<=0 then return end
    if row.moneyMode=="copper" then return t.free end
    if row.moneyMode~="account" then return end
    remaining=remaining or C.Balance()
    if not remaining then return AAC.Patch2502.text.linked end
    local free=row.buyoutPrice<=remaining
    return (free and t.free or t.regular).." · "..t.left..": "..AAC.BuyOrders.Money(remaining,"account"),free and row.buyoutPrice or 0
end
function C.AddFees(lines,items)
    local balance
    for i,item in ipairs(items) do
        if item.linkedSeller then
            local msg,cost=C.Linked(item,balance)
            if msg then lines[i]=lines[i].."\n"..msg end
            if cost then balance=(balance or C.Balance() or 0)-cost end
        end
    end
end
function C.Layout()
    AAC_BidHeaderStatus:SetText(t.status)
    AAC_SellListCancelButton:SetText(t.cancelShort)
    AAC_SellListProlongButton:SetText(t.extendShort)
    AAC_SellListPromoteButton:SetText(t.promoteShort)
    AAC_SellListPromoteButton:SetWidth(96)
    AAC_SellListCancelButton:SetWidth(80)
end
function C.Prestige()
    if not AAC_FreePromoLabel then return end
    local n=Prestige_GetChargeCount(PrestigeBenefitType_AuctionHouse_Auctioneer) or 0
    AAC_FreePromoLabel:SetText(string.format(native("SELL_FREE_COUNT"),n))
    if n>0 then AAC_FreePromoLabel:SetColor(.45,1,.48) else AAC_FreePromoLabel:SetColor(.72,.72,.72) end
end
function C.ToggleMarket()
    local tools=AAC.SellerTools
    if not tools or not tools.rows or tools.generation~=AAC.SessionGeneration then return end
    C.hiddenPrices=C.hiddenPrices~=tools.rows and tools.rows or nil
    AAC.Sell.List_Update()
    return true
end
function C.MarketPrice(button,r)
    local tools=AAC.SellerTools
    local field=_G[button.."PromotionLeftTime"]
    field:SetWidth(136)
    local valid=tools and tools.rows and tools.generation==AAC.SessionGeneration
    local show=valid and C.hiddenPrices~=tools.rows
    AAC_SellHeaderPromotionLeftTime:SetText((show and t.market or AAC.TradingUI.Text("promotionTime")))
    if not show then return end
    local promotion=(r.promoteTime or 0)>0 and ("\n|cffffd570"..AAC.TradingUI.Text("promotion").." · "..SecondsToTime(r.promoteTime*60).."|r") or ""
    field:SetText("–"..promotion)
    for _,v in ipairs(tools.rows) do
        if v.market and v.link==r.link and v.mode==r.moneyMode and v.count==r.count and v.price==r.buyoutPrice then
            local price=(v.market<v.unit and "|cffff9970" or "|cff86ed99")..AAC.UX.Number(v.market,true).."|r"
            price=price.." "..TEXT(v.mode=="account" and "SYS_MONEY_TYPE_1" or "SYS_MONEY_TYPE_0")
            field:SetText(price..promotion)
            return
        end
    end
end

function C.Remember(r)
    if not r or not r.itemid or not r.name or not r.texture or (r.buyoutPrice or 0)<=0 then return end
    AAC_Viewed=AAC_Viewed or {}
    for i=#AAC_Viewed,1,-1 do if AAC_Viewed[i].id==r.itemid then table.remove(AAC_Viewed,i) end end
    table.insert(AAC_Viewed,1,{id=r.itemid,name=r.name,texture=r.texture,link=r.link,price=r.buyoutPrice,mode=r.moneyMode})
    AAC_Viewed[4]=nil
end
function C.Progress(data,matched)
    if data.SCANPERCENT<100 then return t.loading end
    return string.format(AAC.UX.text.done,matched)
end
local function slot(i,r)
    local f=_G["AAC_Home"..i]
    f.entry=r
    if not r then f:Hide();return end
    local n=f:GetName()
    local icon=_G[n.."Icon"]
    icon:SetTexture(r.texture or "Interface/Icons/Icon-Default")
    icon:SetVisible(r.texture~=nil)
    local label=_G[n.."Name"]
    move(label,f,r.texture and 32 or 3,5,r.texture and 136 or 240,18)
    label:SetText(r.name)
    label:SetColor(.9,.87,.8)
    local value=_G[n.."Value"]
    value:SetText(r.time and SecondsToTime(r.time*60) or r.price and AAC.UX.Number(r.price,true) or "")
    if r.price and r.mode=="account" then value:SetColor(.43,.81,1) else value:SetColor(1,.86,.48) end
    local currency=_G[n.."Currency"]
    currency:SetVisible(r.price~=nil)
    if r.price then
        local x=r.mode=="account" and 1 or 0
        currency:SetTexCoord(x/64,(x+1)/64,0,1)
    end
    f:Show()
end
function C.Own()
    if not AAC_DashboardFrame or not AAC_DashboardFrame:IsVisible() then return end
    local own={}
    for i=1,GetAuctionNumSellItems() do
        local name,_,_,texture,_,time=GetAuctionSellItemInfo(i)
        if name and time then own[#own+1]={own=true,name=name,texture=texture,time=time,link=GetAuctionSellItemLink(i)} end
    end
    table.sort(own,function(a,b)return a.time<b.time end)
    for i=1,3 do slot(6+i,own[i] or (i==1 and {own=true,name=t.empty} or nil)) end
end
function C.Home()
    AAC_DashboardDescriptionFrame:Hide()
    AAC_HomeTitle1Label:SetText(native("RECENTLY_VIEWED"))
    AAC_HomeTitle2Label:SetText(AAC_BROWSE_SAVED_SEARCH_TITLE)
    AAC_HomeTitle3Label:SetText(t.soon)
    AAC_HomeOffersLabel:SetText(t.featured)
    move(AAC_DashboardCurrency,AAC_DashboardFrame,394,154,265,36)
    move(AAC_DBAuctionPlayerGold,AAC_DashboardCurrency,0,11)
    move(AAC_DBAuctionPlayerDiamond,AAC_DashboardCurrency,127,11)
    move(AAC_DashboardRefreshButton,AAC_DashboardFrame,670,162,140,24)
    local saved={}
    for j,folder in ipairs(AAC_SavedSearch or {}) do
        for k,r in ipairs(folder.contents or {}) do
            if #saved<3 then saved[#saved+1]={name=r.name,folder=j,index=k} end
        end
    end
    for i=1,3 do
        slot(i,(AAC_Viewed or {})[i] or (i==1 and {name=t.select} or nil))
        slot(i+3,saved[i] or (i==1 and {name=t.save,manage=true} or nil))
    end
    C.Own()
end
function C.Tip(f)
    local r=f.entry
    if not r then return end
    GameTooltip:SetOwner(f,"ANCHOR_RIGHT")
    if r.link then GameTooltip:SetHyperLink(r.link) else GameTooltip:SetText(r.name) end
    if r.price then GameTooltip:AddLine(AAC.BuyOrders.Money(r.price,r.mode),1,.85,.35) end
    GameTooltip:Show()
end
function C.Open(i)
    local r=_G["AAC_Home"..i].entry
    if not r or AAC.Market.TransactionPending() then return end
    GameTooltip:Hide()
    if r.own then
        AAC.Main.ClickTab(3)
        if r.time then AAC_SellEditBox:SetText(r.name) end
        return
    end
    AAC.Main.ClickTab(1)
    if r.folder then AAC.SavedSearch.Search(r.folder,r.index)
    elseif r.manage then AAC.SavedSearch.ExpandButton_OnClick()
    elseif r.id then
        AAC.Browse.ResetButton_OnClick()
        AAC_BrowseNameEditBox:SetText((r.name:gsub("%s+%+%d+%s*$","")))
        AAC.Browse.ExecuteSearch()
    end
end

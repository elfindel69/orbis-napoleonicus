"""Editorial content of the site: eras and event pages.
Era intros and event overviews are written from the Timeline (which wins in conflicts)."""

ERAS = [
    dict(slug='imperial-zenith', title='The Imperial Zenith', start=1804, end=1815,
         lede='From the coronation of Napoleon to the eve of the Treaty of Vienna: the years in which the Empire chose to consolidate rather than march on Moscow.',
         intro=[
             'Napoleon crowned himself Emperor of the French in 1804. Austerlitz (1805), the dissolution of the Holy Roman Empire and the creation of the Confederation of the Rhine (1806), then the Treaty of Tilsit (1807) made France the arbiter of the continent, and Austria was defeated once more in 1809.',
             'In 1812 the history of this world parts from our own: Napoleon chooses not to invade Russia and strengthens his alliances instead. Spain stays in the French orbit; by a Valençay-style agreement Ferdinand VII returns to the Spanish throne in 1813, and with French support the Spanish monarchy keeps its American empire. There are no Bolivarian Wars.',
         ]),
    dict(slug='pax-napoleonica', title='Pax Napoleonica', start=1816, end=1847,
         lede='The Treaty of Vienna gives the Napoleonic order its legal form; the Empire passes to Napoleon II and begins to industrialise.',
         intro=[
             'The Treaty of Vienna (1816) recognises French supremacy in Europe in a general peace with Britain. Napoleon I dies in 1822; his eleven-year-old son reigns as Napoleon II under the regency of Davout and Talleyrand, and is crowned by Pope Pius VIII in 1829.',
             'France reorganises the former Dutch East Indies as the Dominion of Insulindia (1825), conquers the Algerian coast (1825–1828) and lays railways and telegraph lines across Europe from 1840. Spanish America breaks away slowly and piece by piece: Paraguay (1818), Mexico (1821), Uruguay (1828), Gran Colombia (1829), Argentina (1835), Chile (1844).',
         ]),
    dict(slug='revolutions-and-divided-states', title='Revolutions and Divided States', start=1848, end=1869,
         lede='The People\'s Spring is crushed, the Crimean War checks Russia, and North America splits in two.',
         intro=[
             'The revolutions of 1848 fail to unify Germany or Italy: France suppresses the uprisings in its client states while Austria, helped by Russia, crushes Hungary. France, Britain and the Ottomans defeat Russia in the Crimean War (1853–1856). Napoleon III succeeds his father in 1860.',
             'Across the Atlantic, the American Civil War ends in a stalemate; the Treaty of Charleston (1866) recognises the Confederate States of America, which must abolish slavery by 1888. In Germany, the Prussian-Austrian War of 1866 leads to two rival federations, the Prussian-led North German Confederation and the South German Federation under Bavaria and Austrian patronage (1867).',
         ]),
    dict(slug='age-of-empire', title='The Age of Empire', start=1870, end=1900,
         lede='France buys Alaska, Italy takes Rome, Prussia is beaten and Africa is partitioned.',
         intro=[
             'Ruined by the Crimean War, Russia sells Alaska to France in 1870. The Beauharnais Kingdom of Italy absorbs the Papal States in 1871, and the Brussels Conference (1884) divides Africa among the European powers, leaving only Kongo and Ethiopia independent.',
             'The long-avoided Franco-Prussian War finally breaks out in 1887: France and Austria-Hungary defeat Prussia in 1888 and end its bid for German unification. Italy annexes Venetia (1889), Poland becomes a kingdom (1892), and France ends the century at the head of a world empire from Morocco to Indochina.',
         ]),
    dict(slug='crisis-of-the-imperial-order', title='Crisis of the Imperial Order', start=1901, end=1939,
         lede='War on the Rhine, colonial revolt, depression, and a wave of nationalist coups from Berlin to Richmond.',
         intro=[
             'The North German Confederation rearms, and the Franco-German War (1911–1914) ends with the Treaty of Cologne and the French annexation of the Rhineland. At home, France moves towards parliamentary rule (1915) while the Great Colonial Revolt of 1916 and the Great Depression of 1923 shake the empire. Napoleon IV succeeds Alexander I in 1924; Italy declares full independence in 1925.',
             'From 1930 a wave of nationalist regimes takes power: Ernst Röhm in the NGC, Italo Balbo in Italy, Alexander Kolchak in Russia, Wang Jingwei in China, Theodore G. Bilbo in the CSA. France and Austria-Hungary answer with the Liberty Pact (1932), while Spain falls into civil war (1934).',
         ]),
    dict(slug='great-european-war-era', title='The Great European War', start=1940, end=1949,
         lede='The NGC and Nationalist Italy are destroyed; a new European order, the United Nations and the atomic age follow.',
         intro=[
             'In 1940 the NGC and Nationalist Italy attack the South German Federation, the Rhineland and the Two Sicilies. By 1942 France and Austria-Hungary have destroyed both regimes. The peace settlement splits the NGC into the Republic of Prussia, the Kingdom of Hanover and Schleswig-Holstein, gives Poland East Prussia, Danzig, Farther Pomerania and Silesia, and unifies Italy under the House of Bourbon-Two Sicilies.',
             'The United Nations is founded in 1943, with its headquarters in New York. Korea wins its independence from Japan (1945–1949), France detonates the first atomic bomb in 1947, and the 1948 Constitution makes the Emperor a largely ceremonial figure. Decolonisation begins.',
         ]),
    dict(slug='cold-war-and-space-race', title='Cold War and Space Race', start=1950, end=1988,
         lede='Liberal and Nationalist blocs face off from the Andes to the Moon, and France plants the first flag on the lunar surface.',
         intro=[
             'The French Union (1950) and later the Francosphere (1971) manage the end of the French colonial empire, while the British Empire unwinds between 1947 and 1975. The Liberal Bloc of France, the United States, Britain and Austria-Hungary faces the Nationalist Bloc of the CSA, Russia and China in proxy wars from Indochina to Brazil and the Andes.',
             'The CSA opens the Space Race with Columbia-1 in 1957, but France sends the first man into space (1961) and lands the first humans on the Moon with Lune-1 (1969). Austria-Hungary becomes the Danubian Federation (1972), and the German states begin to come back together in 1980 and 1985.',
         ]),
    dict(slug='union-and-renewal', title='Union and Renewal', start=1989, end=2025,
         lede='The European Union is founded, the Nationalist Bloc collapses and the United States is whole again.',
         intro=[
             'The European Union is founded under French leadership in 1989 and soon includes the Danubian Federation, the United Kingdom, Spain and Portugal. Nationalist Russia collapses in 1998 and the CSA in 1999; the Federal Republic of Germany is formed in 2000, and the United States formally reunifies in 2005.',
             'Russia and China democratise step by step, from local elections to Alexei Navalny\'s election as President of Russia (2020) and China\'s first fully democratic general elections (2022). In 2020 France retrocedes the Rhineland and Baden to Germany.',
         ]),
]

# Map years available in map/ (no 1990 map).
MAPS = [1816, 1836, 1850, 1875, 1900, 1936, 1950, 1975, 2000, 2025]

# Event pages. `patterns` are regexes searched in every Timeline item; the first match
# in an item becomes a link, and matching items form the event's chronology.
# `years` = (start, end) inclusive window in which the patterns are searched;
# `whole` = Timeline entry labels whose every item belongs to the event.
EVENTS = [
    dict(slug='divergence-of-1812', title='The Divergence of 1812', dates='1812', kind='Turning point',
         years=(1812, 1813), patterns=[r'~chooses not to invade Russia', r'~No Bolivarian Wars'],
         lede='The decision that separates this world from our own: Napoleon does not march on Moscow.',
         overview=[
             'In our history, Napoleon invaded Russia in June 1812 and lost the Grande Armée in the retreat from Moscow. In this world he chooses not to invade, and spends the year reinforcing the alliances he built after Austerlitz, Tilsit and Wagram instead.',
             'The consequences are felt at once. Spain stays in the French orbit: by a Valençay-style agreement, Ferdinand VII returns to the Spanish throne in 1813 in place of Joseph Bonaparte, and French-backed stability means there are no Bolivarian Wars in Spanish America. When the long war with Britain ends, it ends with the Treaty of Vienna of 1816, signed by an Emperor whose continental allies are still bound to him.',
         ], related=['treaty-of-vienna']),
    dict(slug='treaty-of-vienna', title='Treaty of Vienna', dates='12 June 1816', kind='Treaty',
         years=(1816, 1838), patterns=[r'Treaty of Vienna'], doc='Treaty of Vienna', drop=0,
         lede='The general peace that closes the Napoleonic Wars and recognises French supremacy in Europe.',
         related=['divergence-of-1812', 'german-question']),
    dict(slug='peoples-spring', title="The People's Spring", dates='1848', kind='Revolutions',
         years=(1846, 1848), patterns=[r"People's Spring", r'~German liberal movements'], whole=['1848'],
         lede='The revolutions of 1848 sweep Europe but fail to unify Germany or Italy.',
         overview=[
             'In 1848 revolutions break out across Europe, driven by demands for liberal reform, national unity and better economic conditions. Unlike in our history, they fail almost everywhere. France suppresses the uprisings in its client states, Italy and the Confederation of the Rhine, and Germany remains fragmented between French intervention and Prussian resistance.',
             'Austria faces internal dissent but survives intact under Ferdinand I, crushing the Hungarian revolution with Russian help. In France itself, Napoleon II answers unrest with moderate liberal reforms while keeping strong imperial authority, and in 1850 he proposes a European Continental Alliance to bind France\'s allies through trade and infrastructure.',
         ], related=['german-question', 'treaty-of-vienna']),
    dict(slug='crimean-war', title='Crimean War', dates='1853–1856', kind='War',
         years=(1853, 1870), patterns=[r'Crimean War'],
         lede='France, Britain and the Ottoman Empire defeat Russia and close the Balkans to Russian expansion.',
         overview=[
             'From 1853 to 1856 France, Britain and the Ottoman Empire fight Russia and defeat it, preventing further Russian expansion into the Balkans. The Treaty of Paris (1856) ends the war and maintains the balance of power in Europe.',
             'The war leaves Russia ruined for a generation. In 1870, unable to hold its American possession, it sells Alaska to France rather than to the United States: French Alaska, with Port-Napoléon as its capital, becomes one of the Empire\'s most unusual territories.',
         ], related=['revolutions-and-divided-states']),
    dict(slug='american-civil-war', title='American Civil War', dates='1861–1866', kind='War',
         years=(1861, 1875), patterns=[r'American Civil War', r'US Civil War', r'Treaty of Charleston', r'~CSA as a belligerent', r'~CSA advances in the war'],
         lede='A stalemate that leaves North America divided between the United States and the Confederate States.',
         overview=[
             'The war begins in 1861 when the Confederate States of America secede from the Union. In 1862 France and the United Kingdom recognise the CSA as a belligerent power and send economic and military support, stopping short of full diplomatic recognition. Supplied by Britain and France, Confederate armies advance in 1864, and the Union struggles to hold the Midwest and the border states.',
             'By 1865 both sides are exhausted and the war ends in a stalemate. The Treaty of Charleston (1866) recognises the Confederate States of America in exchange for a promise to abolish slavery by 1888 at the latest; the CSA formally abolishes it in 1875. The division of North America shapes the following century, until the collapse of the CSA in 1999 and the reunification of the United States in 2005.',
         ], related=['fall-of-the-nationalist-bloc', 'cold-war']),
    dict(slug='german-question', title='The German Question', dates='1846–2020', kind='Theme',
         years=(1846, 2020), patterns=[r'Prussian-Austrian War', r'North German Confederation(?= is formed)', r'NGC(?= is dismantled)', r'North German Union', r'German Union', r'FRG is formed', r'Retrocession of the Rhineland', r'~German liberal movements'],
         lede='How France kept Germany divided for a century and a half, and how Germany came back together.',
         overview=[
             'After 1816 the German states of the south and west belong to the Confederation of the Rhine under French protection, while Prussia holds the north-east. Calls for unification in 1846 and 1848 come to nothing. The Prussian-Austrian War of 1866 ends with two rival federations in 1867: the Prussian-led North German Confederation (NGC) and the South German Federation (SGF) under Ludwig II of Bavaria and Austrian patronage.',
             'Prussia\'s attempts to unify Germany by force fail twice: in the Franco-Prussian War (1887–1888) and in the Franco-German War (1911–1914), after which France annexes the Rhineland. The nationalist NGC of Ernst Röhm is destroyed in the Great European War, and the 1942 settlement splits it into the Republic of Prussia, the Kingdom of Hanover and the Duchy of Schleswig-Holstein, while France annexes Baden.',
             'Reunification comes peacefully and in stages: the North German Union (1980), the German Union with the SGF (1985), and the Federal Republic of Germany (2000). In 2020 France retrocedes the Rhineland and Baden.',
         ], related=['franco-prussian-war', 'franco-german-war', 'great-european-war']),
    dict(slug='franco-prussian-war', title='Franco-Prussian War', dates='1887–1888', kind='War',
         years=(1870, 1889), patterns=[r'Franco-Prussian'], whole=['1887', '1888'],
         lede='Avoided in 1870, the war comes in 1887 and ends Prussia\'s bid for German unification.',
         overview=[
             'In 1870 Prussia is still too weak to challenge France, and the war of our history does not happen. Tensions grow through the 1880s as France strengthens its army in answer to Prussian ambitions in the Rhineland.',
             'War breaks out in 1887 over the Rhineland, after border disputes and Prussian attempts to unify Germany. In 1888 France and Austria-Hungary defeat Prussia, which must give up its claims to the Rhineland, now occupied by French troops. Prussia\'s bid for German unification is over for a generation.',
         ], related=['german-question', 'franco-german-war']),
    dict(slug='franco-german-war', title='Franco-German War', dates='1911–1914', kind='War',
         years=(1902, 1915), patterns=[r'Franco-German War', r'Treaty of Cologne', r'First German Crisis', r'~aggressive military buildup'], whole=['1911', '1912', '1913', '1914'],
         lede='Three years of war that end with the Treaty of Cologne and the French annexation of the Rhineland.',
         overview=[
             'From 1902 the North German Confederation under William II rearms. The First German Crisis of 1909, a standoff over the Low Countries, ends without war, but in 1911 the assassination of a French diplomat in the Rhineland, under French occupation since 1888, sets off the Franco-German War.',
             'French forces take Westphalia and Saxony in 1912, but the NGC, backed by Britain, resists fiercely, and in 1913 a British blockade strikes at French colonial trade. The United States stays neutral while the CSA supports France. The Treaty of Cologne (1914) ends the war: France formally annexes the Rhineland but lets Northern Germany survive as a separate state.',
         ], related=['german-question', 'franco-prussian-war', 'great-european-war']),
    dict(slug='great-european-war', title='Great European War', dates='1940–1942', kind='War',
         years=(1930, 1943), patterns=[r'Great European War', r'Pact of Steel', r'Liberty Pact', r'Italian War', r'~France mobilizes for war', r'~NGC invades Denmark'],
         doc='Great European War', drop=0,
         lede='The war in which France and Austria-Hungary destroy Nationalist Germany and Italy.',
         related=['german-question', 'franco-german-war', 'cold-war']),
    dict(slug='cold-war', title='Cold War', dates='1947–1999', kind='Conflict',
         years=(1947, 1999), patterns=[r'~nuclear', r'Indochina Conflict', r'Andean War', r'Operation Concord', r'Brazilian Civil War', r'Kongo Crisis'],
         doc='Cold War', drop=1,
         lede='The long struggle between the Liberal Bloc and the Nationalist Bloc.',
         related=['space-race', 'fall-of-the-nationalist-bloc', 'great-european-war']),
    dict(slug='space-race', title='Space Race', dates='1957–1999', kind='Competition',
         years=(1957, 1999), patterns=[r'Space Race', r'~first satellite', r'~into space', r'~astronauts', r'~moon probe', r'~Space Center'],
         doc='The Space Race', drop=1,
         lede='A four-way race between France, the United States, the CSA and Russia.',
         related=['projet-lune', 'cold-war']),
    dict(slug='projet-lune', title='Projet Lune', dates='1962–1969', kind='Space programme',
         years=(1962, 1969), patterns=[r'Lune-1', r'~on the Moon'],
         doc='Projet Lune', drop=1,
         lede='France\'s Moon programme, crowned by the Lune-1 landing of 1969.',
         related=['space-race', 'cold-war']),
    dict(slug='fall-of-the-nationalist-bloc', title='Fall of the Nationalist Bloc', dates='1998–2005', kind='Political change',
         years=(1975, 2022), patterns=[r'Collapse of Nationalist Russia', r'Confederate States of America \(CSA\) collapses', r'Russian Federation(?= is founded)', r'USA formally reunifies', r'Spanish democratic transition', r'Carnation Revolution'],
         lede='Nationalist Russia and the CSA collapse; the United States reunifies.',
         overview=[
             'The Nationalist Bloc unravels from its edges. Portugal\'s Carnation Revolution (1974) ends authoritarian rule there, Spain makes its democratic transition under King Juan Carlos between 1991 and 1994, and joins the European Union in 1995.',
             'Nationalist Russia collapses in 1998 amid democratic uprisings; the Russian Federation is founded in 1999, with Moscow as its capital again, and begins a slow transition to democracy that leads to Alexei Navalny\'s election in 2020. The Confederate States of America collapse the same year, 1999, ending nationalist rule in the Americas, and in 2005 the United States formally reunifies, incorporating the former Confederate territories.',
         ], related=['cold-war', 'american-civil-war', 'european-union']),
    dict(slug='european-union', title='European Union', dates='1989–', kind='Institution',
         years=(1989, 2025), patterns=[r'\bEU\b'],
         lede='Founded in 1989 under French leadership, the Union gradually brings the whole of Western and Central Europe together.',
         overview=[
             'The European Union is founded in 1989, led by France as the dominant European power. The Danubian Federation joins in 1990 and the United Kingdom in 1991, completing Western European integration; Spain follows in 1995 after its democratic transition, and Portugal in 2000.',
             'The Union has no single currency. Its defence is organised through an EU defence pact rather than a separate Atlantic alliance.',
         ], related=['fall-of-the-nationalist-bloc', 'cold-war']),
]

# ---------- Countries (2025) ----------
# Map legend labels that differ from the List of Leaders 2025 names.
MAP_ALIAS = {'Canada': 'Dominion of Canada', 'Ivory Coast': 'Côte d’Ivoire', 'Kirgizstan': 'Kyrgyzstan',
             'NZL': 'New Zealand', 'PNG': 'Papua New Guinea', 'SAF': 'South Africa',
             'West Indies Federation': 'West Indies'}
# Display names for abbreviations used in the List of Leaders.
LONG_NAME = {'UK': 'United Kingdom', 'USA': 'United States', 'UCA': 'United Central America',
             'CAR': 'Central African Republic', 'UAE': 'United Arab Emirates', 'West Indies': 'West Indies Federation'}
# Extra names under which a country appears in the Timeline (regexes, case-sensitive).
TL_ALIAS = {
    'France': [r'France', r'French', r'Napoleon'],
    'UK': [r'Britain', r'British', r'United Kingdom', r'\bUK\b'],
    'USA': [r'United States', r'\bUSA?\b'],
    'Russia': [r'Russia'],
    'China': [r'China', r'Chinese', r'Qing'],
    'Danubian Federation': [r'Danubian Federation', r'Austria', r'\bAUH\b'],
    'Germany': [r'German', r'\bNGC\b', r'\bSGF\b', r'Prussia', r'\bFRG\b', r'Confederation of the Rhine', r'Rhineland'],
    'Italy': [r'Ital', r'Two Sicilies', r'\bTTS\b', r'Sardinia', r'Papal States'],
    'Turkey': [r'Turkey', r'Ottoman'],
    'Korea': [r'Korea'],
    'Japan': [r'Japan'],
    'Congo': [r'Congo', r'Kongo'],
    'Indonesia': [r'Indonesia', r'Insulindia', r'Dutch East Indies', r'\bJava\b'],
    'Vietnam': [r'Vietnam', r'Indochin', r'Annam', r'Tonkin', r'Cochinchina'],
    'Cambodia': [r'Cambodia'],
    'Quebec': [r'Quebec', r'Lower Canada'],
    'Dominion of Canada': [r'(?<!Lower )Canada'],
    'French Alaska': [r'Alaska'],
    'Spain': [r'Spain', r'Spanish'],
    'Portugal': [r'Portug'],
    'Poland': [r'Poland', r'Polish'],
    'Guyana': [r'Guyana', r'French Guiana', r'Kourou'],
    'Libya': [r'Libya', r'Tripolitania'],
    'UCA': [r'\bUCA\b', r'United Central America'],
    'Mexico': [r'Mexic'],
    'Brazil': [r'Brazil'],
    'Egypt': [r'Egypt'],
    'Haiti': [r'Haiti'],
    'Nigeria': [r'Nigeria', r'Sokoto'],
    'Yemen': [r'Yemen'],
    'Greece': [r'Greece', r'Greek'],
    'Serbia': [r'Serbia'],
    'Persia': [r'Persia'],
    'Arabia': [r'Arabia'],
    'Afghanistan': [r'Afghan'],
    'Benin': [r'Benin', r'Dahomey'],
    'Ghana': [r'Ghana', r'Gold Coast', r'Ashanti'],
    'South Africa': [r'South Africa', r'Cape Colony', r'Zulu'],
    'Tanzania': [r'Tanzania', r'Zanzibar'],
    'Oman': [r'Oman'],
    'India': [r'\bIndia\b', r'British Raj', r'Sepoy'],
    'Colombia': [r'Colombia'],
    'Venezuela': [r'Venezuela', r'Gran Colombia'],
    'Ecuador': [r'Ecuador', r'Gran Colombia'],
    'Peru': [r'Peru'],
    'Bolivia': [r'Bolivia'],
    'Cuba': [r'Cuba'],
}

# States on the 2025 map that have no row in the List of Leaders 2025 (provisional values shown as such).
EXTRA_COUNTRIES = []

# Detailed nation pages: country name in the List of Leaders -> sheet and media.
# Paths are relative to the sources folder, except anthem and pm_photo (relative to src/).
NATION_SHEETS = {
    'France': dict(docx='Nations/France/France.docx',
                   flag='Flags/State Flag of France.png', coa='Flags/Bonaparte Grand COA.png',
                   head_portrait='Nations/France/Imperial family/Portraits/Napoleon VII.png', head_title='Emperor',
                   head_name='Napoleon VII',
                   # the Napoleon VII portrait carries a caption band at the bottom: keep the top 1410 px
                   crop={'Napoleon VII': 1410},
                   pm_photo='assets/france/bayrou.jpg', gov_title='Prime Minister',
                   portraits='Nations/France/Imperial family/Portraits',
                   family_dir='Nations/France/Imperial family',
                   family_docs=['House Bonaparte', 'Imperial Family - 2025', 'Empress Diane'],
                   anthem='assets/france/chant-du-depart.mp3',
                   anthem_credit='Georges Thill and the Musique de la Garde républicaine',
                   dynasty='House of Bonaparte'),
    'Danubian Federation': dict(docx='Nations/DF/Danubian Federation.docx',
                   flag='Flags/DF flag.png', coa='Flags/DF coa.png',
                   head_portrait='Nations/DF/Imperial family/Portraits/Charles II.jpg', head_title='Emperor',
                   head_name='Charles II', head_note='Karl von Habsburg, reigning since 2007',
                   pm_photo='assets/df/chancellor.jpg', gov_title='Federal Chancellor',
                   portraits='Nations/DF/Imperial family/Portraits',
                   family_dir='Nations/DF/Imperial family', family_docs=[],
                   anthem='assets/df/gott-erhalte.mp3',
                   anthem_credit='Historical recording, 1910s',
                   dynasty='House of Habsburg-Lorraine'),
}
